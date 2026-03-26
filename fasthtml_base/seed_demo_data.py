"""Seed demo data for CreatorOps - makes the app look alive!"""
import random
from datetime import datetime, timedelta
from core.db import execute, query_one

# Sample data
FAN_NAMES = [
    ("BigSpender87", "Marcus", "vip"),
    ("SweetiePie", "Emma", "subscriber"),
    ("GymBro420", "Jason", "subscriber"),
    ("NightOwl", "Sarah", "free"),
    ("TechGuru", "David", "vip"),
    ("BeachLover", "Jessica", "subscriber"),
    ("MusicFan99", "Alex", "subscriber"),
    ("ArtCollector", "Michael", "vip"),
    ("Bookworm", "Lisa", "free"),
    ("Wanderlust", "Chris", "subscriber"),
]

WARDROBE_ITEMS = [
    ("Red Lace Bodysuit", "lingerie", "red,lace,bodysuit", "Red"),
    ("Black Leather Set", "lingerie", "black,leather,edgy", "Black"),
    ("White Bikini", "swimwear", "white,beach,summer", "White"),
    ("Yoga Pants + Sports Bra", "athletic", "fitness,gym,athletic", "Purple"),
    ("Silk Robe", "casual", "silk,luxury,morning", "Champagne"),
    ("Cosplay Outfit - Catwoman", "cosplay", "catwoman,superhero,black", "Black"),
    ("Pink Lingerie Set", "lingerie", "pink,cute,romantic", "Pink"),
    ("Denim Shorts + Tank", "casual", "casual,summer,denim", "Blue"),
    ("Evening Gown", "formal", "elegant,formal,red carpet", "Gold"),
    ("Gym Shark Leggings", "athletic", "gym,fitness,workout", "Teal"),
]

POST_TITLES = [
    ("Morning Vibes ☀️", "free", "Just woke up looking like this..."),
    ("Gym Gains 💪", "free", "Leg day = best day!"),
    ("Behind the Scenes 🎬", "ppv", "Exclusive BTS from today's shoot"),
    ("New Lingerie Try-On 👀", "ppv", "Just got this in the mail..."),
    ("Beach Day! 🏖️", "story", "Soaking up the sun"),
    ("Q&A Time!", "free", "Ask me anything!"),
    ("Special Request Content 🔥", "ppv", "You asked, I delivered"),
    ("Coffee Chat ☕", "story", "Good morning!"),
    ("Workout Routine", "free", "Here's what I do..."),
    ("Exclusive Message 💌", "message", "Special DM for my VIPs"),
]

MESSAGE_TEMPLATES = [
    ("Morning Greeting", "Good morning {{fan_name}}! 🌅 How are you today?"),
    ("Thank You", "Thank you so much {{fan_name}}! You're the best! 💖"),
    ("VIP Welcome", "Welcome to VIP, {{fan_name}}! You're going to love the exclusive content 🔥"),
    ("PPV Promo", "Hey {{fan_name}}, just posted something special you might like 👀"),
    ("Check In", "Haven't heard from you in a while {{fan_name}}, everything ok? 💭"),
]


def seed_demo_data(user_id: int = 1):
    """Seed demo data for all modules."""
    print(">> Seeding demo data...")
    
    # 1. Earnings - 90 days of data
    print(">> Creating earnings data...")
    for i in range(90):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        
        # Randomize revenue with some patterns
        base_subs = random.randint(8000, 15000)  # $80-$150
        tips = random.randint(2000, 8000) if random.random() > 0.3 else random.randint(10000, 25000)  # Some big tip days
        ppv = random.randint(5000, 20000) if random.random() > 0.4 else 0
        other = random.randint(0, 3000)
        
        # Subscriber counts with slight growth
        new_subs = random.randint(5, 20)
        churned = random.randint(2, 10)
        total_subs = 450 + (90 - i) * 2  # Growing over time
        
        execute("""
            INSERT OR IGNORE INTO earnings 
            (user_id, date, platform, subs_revenue, tips_revenue, ppv_revenue, other_revenue, 
             new_subs, total_subs, churned_subs)
            VALUES (?, ?, 'onlyfans', ?, ?, ?, ?, ?, ?, ?)
        """, [user_id, date, base_subs, tips, ppv, other, new_subs, total_subs, churned])
    
    # 2. Fans and Messages
    print(">> Creating fans and messages...")
    for username, display_name, tier in FAN_NAMES:
        # Create fan
        total_spend = random.randint(5000, 50000) if tier == 'vip' else random.randint(1000, 10000)
        platform_id = f"of_{random.randint(100000, 999999)}"
        fan_id = execute("""
            INSERT OR IGNORE INTO fan (user_id, platform_id, username, display_name, tier, total_spend)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [user_id, platform_id, username, display_name, tier, total_spend])
        
        if fan_id:
            # Create thread
            thread_id = execute("""
                INSERT INTO message_thread (user_id, fan_id, unread_count, last_msg_text, last_msg_at)
                VALUES (?, ?, ?, ?, ?)
            """, [user_id, fan_id, 0, f"Thanks {display_name}! 💖", 
                  (datetime.now() - timedelta(hours=random.randint(1, 72))).isoformat()])
            
            # Add a few messages
            for j in range(random.randint(2, 8)):
                from_creator = j % 2 == 0
                messages = [
                    "Hey! Love your content!",
                    "Thanks so much!",
                    "When's the next post?",
                    "Just sent you a tip!",
                    "You're amazing!",
                    "Check your DMs"
                ]
                execute("""
                    INSERT INTO message (thread_id, from_creator, text, sent_at)
                    VALUES (?, ?, ?, ?)
                """, [thread_id, 1 if from_creator else 0, random.choice(messages),
                      (datetime.now() - timedelta(hours=random.randint(1, 168))).isoformat()])
    
    # 3. Message Templates
    print(">> Creating message templates...")
    for name, content in MESSAGE_TEMPLATES:
        execute("""
            INSERT OR IGNORE INTO message_template (user_id, name, body)
            VALUES (?, ?, ?)
        """, [user_id, name, content])
    
    # 4. Wardrobe Items
    print(">> Creating wardrobe items...")
    wardrobe_ids = []
    for name, category, tags, color in WARDROBE_ITEMS:
        times_worn = random.randint(5, 30)
        tips = random.randint(10000, 80000)  # $100-$800 total
        ppv = random.randint(5000, 40000)
        last_worn = (datetime.now() - timedelta(days=random.randint(1, 30))).strftime('%Y-%m-%d')
        
        item_id = execute("""
            INSERT INTO wardrobe_item 
            (user_id, name, description, category, tags, color_primary, times_worn, 
             total_tips, total_ppv_revenue, last_worn_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [user_id, name, f"Gorgeous {category} piece", category, tags, color, 
              times_worn, tips, ppv, last_worn])
        
        wardrobe_ids.append(item_id)
    
    # 5. Scheduled Posts
    print(">> Creating scheduled posts...")
    for i in range(14):  # Next 2 weeks
        post_date = (datetime.now() + timedelta(days=i+1)).strftime('%Y-%m-%d')
        title, post_type, caption = random.choice(POST_TITLES)
        
        status = 'scheduled' if i < 10 else 'draft'
        revenue_target = random.randint(5000, 20000) if post_type == 'ppv' else 0
        
        post_id = execute("""
            INSERT INTO post_schedule 
            (user_id, post_date, post_type, status, title, caption, revenue_target)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [user_id, post_date, post_type, status, title, caption, revenue_target])
        
        # Link 1-2 random wardrobe items
        if wardrobe_ids and random.random() > 0.3:
            linked = random.sample(wardrobe_ids, min(random.randint(1, 2), len(wardrobe_ids)))
            for wid in linked:
                execute("INSERT INTO post_wardrobe (post_id, wardrobe_id) VALUES (?, ?)", 
                       [post_id, wid])
    
    print("OK Demo data seeded successfully!")
    print(f"   - 90 days of earnings")
    print(f"   - {len(FAN_NAMES)} fans with messages")
    print(f"   - {len(MESSAGE_TEMPLATES)} message templates")
    print(f"   - {len(WARDROBE_ITEMS)} wardrobe items")
    print(f"   - 14 scheduled posts")


if __name__ == "__main__":
    # Get first user or use user_id 1
    user = query_one("SELECT id FROM user LIMIT 1")
    if user:
        seed_demo_data(user['id'])
    else:
        print("ERROR: No user found. Please create an account first!")
