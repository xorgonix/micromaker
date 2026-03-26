# Stripe Setup for CreatorOps Billing

## Overview
CreatorOps now has Stripe subscription billing to charge your creator clients monthly.

## Setup Steps

### 1. Create a Stripe Account
1. Go to https://stripe.com and sign up
2. Complete verification (for production)
3. Get your API keys from Dashboard → Developers → API keys

### 2. Create Products and Prices
In Stripe Dashboard → Products:

**Pro Plan:**
- Name: CreatorOps Pro
- Price: $29/month (recurring)
- Copy the **Price ID** (starts with `price_...`)

**Enterprise Plan:**
- Name: CreatorOps Enterprise  
- Price: $99/month (recurring)
- Copy the **Price ID** (starts with `price_...`)

### 3. Configure Environment Variables
Add to your `.env` file:

```bash
# Stripe Keys (test mode)
STRIPE_SECRET_KEY=sk_test_xxxxxxxxxxxxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxxxxxxxxxxxx

# Product Price IDs
STRIPE_PRO_PRICE_ID=price_xxxxxxxxxxxxx
STRIPE_ENTERPRISE_PRICE_ID=price_xxxxxxxxxxxxx

# Webhook Secret (after step 4)
STRIPE_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxx
```

### 4. Setup Webhook Endpoint
In Stripe Dashboard → Developers → Webhooks:

1. Click "Add endpoint"
2. Endpoint URL: `https://yourdomain.com/webhooks/stripe`
3. Select events:
   - `checkout.session.completed`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `payment_intent.succeeded`
4. Copy the **Signing secret** to `.env`

**For local testing**, use Stripe CLI:
```bash
stripe listen --forward-to localhost:5001/webhooks/stripe
```

### 5. Test Mode vs Live Mode
- Start with **Test Mode** (keys start with `sk_test_`)
- Use test card: `4242 4242 4242 4242` (any future date, any CVC)
- When ready, switch to **Live Mode** keys in production

## Features Enabled

### Free Plan
- 30 days analytics
- 5 message templates
- Basic features

### Pro Plan ($29/mo)
- Unlimited analytics
- AI caption generation
- Google Calendar sync
- Webhooks
- Priority support

### Enterprise Plan ($99/mo)
- Everything in Pro
- Multi-platform support
- API access
- White-label option
- Dedicated support

## User Flow

1. User registers (starts on Free plan)
2. User visits `/billing` 
3. Clicks "Upgrade to Pro"
4. Redirected to Stripe Checkout
5. Completes payment
6. Webhook updates user to Pro plan
7. User gains access to Pro features

## Managing Subscriptions

Users can manage their subscription via:
- **Billing page** → "Manage Subscription" button
- Redirects to Stripe Customer Portal
- Can update payment method, cancel, view invoices

## Testing

1. Start server: `python app/app.py`
2. Login as admin
3. Visit http://localhost:5001/billing
4. Click "Upgrade to Pro"
5. Use test card: `4242 4242 4242 4242`
6. Complete checkout
7. Webhook fires → user upgraded

## Production Checklist

- [ ] Switch to Live Mode keys
- [ ] Set up production webhook endpoint
- [ ] Verify webhook secret
- [ ] Test subscription flow end-to-end
- [ ] Set up Stripe billing emails
- [ ] Configure tax settings (if needed)
- [ ] Add terms of service link
- [ ] Enable 3D Secure for international cards

## Notes

- All amounts stored in cents (avoid floating point issues)
- Subscriptions auto-renew until canceled
- Users can cancel anytime (access until period ends)
- Failed payments → user status becomes `past_due`
- After 3 failed attempts → subscription canceled

## Support

Stripe Docs: https://stripe.com/docs
Dashboard: https://dashboard.stripe.com
