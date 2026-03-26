"""Stripe billing integration for CreatorOps SaaS."""
import os
import stripe
from typing import Dict, Any, Optional
from core.db import query_one, execute

# Initialize Stripe (set your keys in .env)
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_...')

# Plan pricing (in cents)
PLANS = {
    'starter': {
        'name': 'Starter (Bronze)',
        'price': 1995,  # $19.95 CAD/month
        'stripe_price_id': os.getenv('STRIPE_STARTER_PRICE_ID', 'price_1SPRilIyZL2JziWigIRYn2Iz'),
        'trial_days': int(os.getenv('TRIAL_DAYS', '7')),  # Default 7 day trial
        'features': [
            'Up to 90 days analytics',
            '10 message templates',
            'Basic wardrobe tracking',
            'Manual data entry',
            '50 AI chats/month',
            'Email support'
        ]
    },
    'pro': {
        'name': 'Pro (Silver)',
        'price': 2995,  # $29.95 CAD/month
        'stripe_price_id': os.getenv('STRIPE_PRO_PRICE_ID', 'price_...'),
        'trial_days': int(os.getenv('TRIAL_DAYS', '7')),  # Default 7 day trial
        'features': [
            'Unlimited analytics history',
            'Unlimited message templates',
            'Advanced wardrobe ROI tracking',
            'AI caption generation (unlimited)',
            '200 AI chats/month',
            'Save chat threads & prompts',
            'Google Calendar sync',
            'Webhook integrations',
            'Priority support'
        ]
    },
    'enterprise': {
        'name': 'Enterprise (Gold)',
        'price': 5995,  # $59.95 CAD/month
        'stripe_price_id': os.getenv('STRIPE_ENTERPRISE_PRICE_ID', 'price_...'),
        'trial_days': int(os.getenv('TRIAL_DAYS', '7')),  # Default 7 day trial
        'features': [
            'Everything in Pro',
            'UNLIMITED AI chats',
            'Multi-model access',
            'Custom system prompts',
            'Multi-platform support',
            'Custom integrations',
            'Dedicated account manager',
            'White-label option',
            'API access'
        ]
    }
}


def get_user_plan(user_id: int) -> Dict[str, Any]:
    """Get user's current subscription plan."""
    user = query_one("SELECT subscription_plan, subscription_status, subscription_ends_at FROM user WHERE id = ?", [user_id])
    if not user:
        return {'plan': 'starter', 'status': 'active'}
    
    return {
        'plan': user['subscription_plan'] or 'starter',
        'status': user['subscription_status'] or 'active',
        'ends_at': user['subscription_ends_at']
    }


def can_use_feature(user_id: int, feature: str) -> bool:
    """Check if user's plan allows a feature."""
    plan_info = get_user_plan(user_id)
    plan = plan_info['plan']
    
    # Feature gates
    feature_gates = {
        'ai_captions': ['pro', 'enterprise'],
        'google_calendar': ['pro', 'enterprise'],
        'webhooks': ['pro', 'enterprise'],
        'unlimited_analytics': ['pro', 'enterprise'],
        'api_access': ['enterprise'],
    }
    
    if feature not in feature_gates:
        return True  # Feature available to all
    
    return plan in feature_gates[feature]


def create_checkout_session(user_id: int, plan: str, success_url: str, cancel_url: str, trial_days: int = None) -> str:
    """Create a Stripe checkout session for subscription."""
    user = query_one("SELECT email, stripe_customer_id FROM user WHERE id = ?", [user_id])
    
    if not user:
        raise ValueError("User not found")
    
    if plan not in PLANS:
        raise ValueError("Invalid plan")
    
    # Create or retrieve Stripe customer
    if user['stripe_customer_id']:
        customer_id = user['stripe_customer_id']
    else:
        customer = stripe.Customer.create(email=user['email'])
        customer_id = customer.id
        execute("UPDATE user SET stripe_customer_id = ? WHERE id = ?", [customer_id, user_id])
    
    # Build session params
    session_params = {
        'customer': customer_id,
        'mode': 'subscription',
        'line_items': [{
            'price': PLANS[plan]['stripe_price_id'],
            'quantity': 1
        }],
        'success_url': success_url,
        'cancel_url': cancel_url,
        'metadata': {'user_id': user_id, 'plan': plan}
    }
    
    # Add trial period if specified
    if trial_days and trial_days > 0:
        session_params['subscription_data'] = {
            'trial_period_days': trial_days
        }
    
    # Create checkout session
    session = stripe.checkout.Session.create(**session_params)
    
    return session.url


def create_billing_portal_session(user_id: int, return_url: str) -> str:
    """Create Stripe billing portal session for managing subscription."""
    user = query_one("SELECT stripe_customer_id FROM user WHERE id = ?", [user_id])
    
    if not user or not user['stripe_customer_id']:
        raise ValueError("No Stripe customer found")
    
    session = stripe.billing_portal.Session.create(
        customer=user['stripe_customer_id'],
        return_url=return_url
    )
    
    return session.url


def handle_subscription_created(subscription: Dict) -> None:
    """Handle subscription.created webhook."""
    user_id = subscription['metadata'].get('user_id')
    if not user_id:
        return
    
    execute("""
        UPDATE user 
        SET subscription_plan = ?,
            subscription_status = ?,
            stripe_subscription_id = ?,
            subscription_ends_at = datetime(?, 'unixepoch')
        WHERE id = ?
    """, [
        subscription['metadata'].get('plan', 'pro'),
        subscription['status'],
        subscription['id'],
        subscription['current_period_end'],
        user_id
    ])


def handle_subscription_updated(subscription: Dict) -> None:
    """Handle subscription.updated webhook."""
    execute("""
        UPDATE user 
        SET subscription_status = ?,
            subscription_ends_at = datetime(?, 'unixepoch')
        WHERE stripe_subscription_id = ?
    """, [
        subscription['status'],
        subscription['current_period_end'],
        subscription['id']
    ])


def handle_subscription_deleted(subscription: Dict) -> None:
    """Handle subscription.deleted webhook - downgrade to starter."""
    execute("""
        UPDATE user 
        SET subscription_plan = 'starter',
            subscription_status = 'canceled',
            stripe_subscription_id = NULL
        WHERE stripe_subscription_id = ?
    """, [subscription['id']])


def handle_payment_succeeded(payment_intent: Dict) -> None:
    """Log successful payment."""
    customer_id = payment_intent.get('customer')
    if not customer_id:
        return
    
    user = query_one("SELECT id FROM user WHERE stripe_customer_id = ?", [customer_id])
    if not user:
        return
    
    execute("""
        INSERT INTO payment (user_id, stripe_payment_id, amount, status, description)
        VALUES (?, ?, ?, 'succeeded', ?)
    """, [
        user['id'],
        payment_intent['id'],
        payment_intent['amount'],
        payment_intent.get('description', 'Subscription payment')
    ])
