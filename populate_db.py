import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
from sqlalchemy import delete, select, update

import models
from database import AsyncSessionLocal, engine
from image_utils import PROFILE_PICS_DIR
from main import app

POPULATE_IMAGES_DIR = Path("populate_images")

# Replace USERS, POSTS and POST_44 in your populate script with these.
# Put the images in the populate_images/ folder using the filenames below.
#
# IMAGE IDEAS (square, 512x512 PNG works well):
#   aria.png    - Hiker silhouette on a mountain ridge at sunrise, orange/pink sky
#   marwa.png   - Flat-lay of a colorful homemade dish on a wooden table (or a cute chef-hat illustration)
#   bean.png    - Close-up photo of a happy corgi with its tongue out
#   faiz.png    - Minimal gym icon: kettlebell + dumbbell on a dark background
#   priya.png   - Pixel-art avatar of a girl with headphones and a laptop
#   (NoPicNate  - no image on purpose, so the default avatar is used)

USERS = [
    {
        "username": "AriaTravels",
        "email": "aria@test.com",
        "password": "TestPassword1!",
        "image": "simage5.png",
    },
    {
        "username": "NoPicNate",
        "email": "nate@test.com",
        "password": "TestPassword2!",
        # No image - uses default
    },
    {
        "username": "ChefMarwa",
        "email": "marwa@test.com",
        "password": "TestPassword3!",
        "image": "simage4.jpg",
    },
    {
        "username": "BeanTheCorgi",
        "email": "bean@test.com",
        "password": "TestPassword4!",
        "image": "simage7.jpg",
    },
    {
        "username": "FitWithFaiz",
        "email": "faiz@test.com",
        "password": "TestPassword5!",
        "image": "simage1.jpg",
    },
    {
        "username": "PixelPriya",
        "email": "priya@test.com",
        "password": "TestPassword6!",
        "image": "simage6",
    },
]

# First in the list = newest post, last = oldest (before POST_44).
POSTS = [
    {
        "title": "Golden Hour Hit Different Today",
        "content": "Caught the sunset from the rooftop and forgot to take a single photo. Sometimes you just have to be there.",
    },
    {
        "title": "Sunday Reset Routine",
        "content": "Clean room, fresh sheets, meal prep, and a long walk. Monday me says thank you. What's in your Sunday reset?",
    },
    {
        "title": "My Corgi Thinks He's a Landlord",
        "content": "Bean stands at the door every morning and inspects everyone who walks in. Rent is due in treats.",
    },
    {
        "title": "Day 30 of Learning Guitar",
        "content": "My fingers hurt, my neighbors are suffering, but I can finally play four chords without stopping. Progress!",
    },
    {
        "title": "Best Biryani Debate, Again",
        "content": "Every family argues about whose biryani is the best. Mine is a war zone. Drop your city's best spot below.",
    },
    {
        "title": "Leg Day Survivors Unite",
        "content": "Did squats yesterday and now stairs are my greatest enemy. Worth it. Hydrate and stretch, friends.",
    },
    {
        "title": "Packing for the North",
        "content": "Booked a trip to Hunza next month. Layers, power bank, and a good camera. Any hidden gems I should not miss?",
    },
    {
        "title": "Pixel Art Practice",
        "content": "Spent the whole evening on a 32x32 sprite of my cat. It looks like a potato with ears, but it's my potato.",
    },
    {
        "title": "Coffee Order Personality Test",
        "content": "Iced latte people are chaotic, black coffee people are calm, chai people are the real winners. Fight me.",
    },
    {
        "title": "Rainy Day Playlist",
        "content": "Lo-fi, soft piano, and a blanket. If you need rainy day song recs, I've got a list ready.",
    },
    {
        "title": "I Finally Finished a Book",
        "content": "First book I've finished in six months. The trick was reading 10 pages a night instead of waiting for free time.",
    },
    {
        "title": "Homemade Pizza Attempt #3",
        "content": "Crust was crispy, cheese was perfect, and I only burned one corner. Attempt #4 will be flawless.",
    },
    {
        "title": "Why Morning Walks Are Underrated",
        "content": "No phone, no headphones, just 20 minutes of fresh air. My mood and focus changed more than I expected.",
    },
    {
        "title": "Tiny Wins Thread",
        "content": "Made my bed, answered that email, drank enough water. Tiny wins count. What was your tiny win today?",
    },
    {
        "title": "New Setup Reveal",
        "content": "Finally upgraded my desk: dual monitors, a warm lamp, and a plant that I swear I will not kill.",
    },
    {
        "title": "Street Food Is a Love Language",
        "content": "Nothing beats a late-night roll from a street cart with friends. Zero regrets, extra chutney.",
    },
    {
        "title": "Beach Cleanup Weekend",
        "content": "We collected 14 bags of trash in two hours. Small groups can make a big difference. Join the next one!",
    },
    {
        "title": "Hot Take: Mondays Are Fine",
        "content": "It's not Monday that's the problem, it's the Sunday scaries. Plan your week on Sunday and watch the dread disappear.",
    },
    {
        "title": "My First 5K Is Done",
        "content": "Finished in 34 minutes and almost cried at the finish line. A year ago I couldn't run for two.",
    },
    {
        "title": "Plant Parent Update",
        "content": "The monstera finally grew a new leaf! I celebrated like it was my own birthday.",
    },
    {
        "title": "Weekend Movie Marathon",
        "content": "Three movies, two bowls of popcorn, zero plans. If you need recs, ask me: I have a list.",
    },
    {
        "title": "Budget Travel Tips That Work",
        "content": "Travel mid-week, book stays with free cancellation, and eat where locals eat. Saved me 40% on my last trip.",
    },
    {
        "title": "Sketching on the Train",
        "content": "Started carrying a tiny notebook for my commute. Turns out strangers make great sketch subjects.",
    },
    {
        "title": "Protein Pancakes That Taste Good",
        "content": "Oats, banana, eggs, and a pinch of cinnamon. Blend and cook. Honestly better than the boxed mix. ",
    },
    {
        "title": "Why I Quit Doomscrolling",
        "content": "Set a 30-minute daily limit on social apps. I've read more, slept better, and weirdly feel less behind in life.",
    },
    {
        "title": "Bean Meets the Snow",
        "content": "First snow for my corgi and he zoomed around like a furry loaf of bread. Peak happiness.",
    },
    {
        "title": "Late Night Coding Snack Ranking",
        "content": "1. Chips 2. Cookies 3. Fruit I pretend to eat. What's your coding snack of choice?",
    },
    {
        "title": "Home Workout, No Gym Needed",
        "content": "20 pushups, 30 squats, 40-second plank, repeat 4 times. Takes 15 minutes and no equipment.",
    },
    {
        "title": "The Joy of Handwritten Letters",
        "content": "Sent a letter to my best friend overseas. She texted me a crying emoji for 10 minutes. Worth the stamp.",
    },
    {
        "title": "Mango Season Is Here",
        "content": "Mango shakes, mango ice cream, mango with literally everything. This is the best time of the year.",
    },
    {
        "title": "Photography Tip: Use the Window",
        "content": "Natural window light beats any lamp. Sit near a window, turn off the overhead light, and watch your photos improve.",
    },
    {
        "title": "Gaming Night With Friends",
        "content": "We played until 3am and lost every match, but the laughs were top tier. Squad goals.",
    },
    {
        "title": "Meal Prep Saved My Week",
        "content": "Two hours on Sunday, five stress-free lunches. Rice, grilled chicken, roasted veggies. Simple and effective.",
    },
    {
        "title": "Sunrise Hike Was Worth the 4am Alarm",
        "content": "Cold hands, tired legs, unbeatable view. Take the early trip at least once in your life.",
    },
    {
        "title": "Learning to Say No",
        "content": "Declined three invitations this week and finally had time to rest. Boundaries are a form of self-respect.",
    },
    {
        "title": "Anyone Else Love Bookstores?",
        "content": "I went in for one book and left with five and a candle. The smell of paper is therapy.",
    },
    {
        "title": "The Great Chai Experiment",
        "content": "Tried adding cardamom and a tiny pinch of black pepper. Game changer for winter evenings.",
    },
    {
        "title": "My Cat Keeps Hiding My Pens",
        "content": "Found six pens under the sofa today. I'm not mad, I'm impressed by the dedication.",
    },
    {
        "title": "Stretching Before Bed Works",
        "content": "Ten minutes of slow stretching before sleep and I wake up less stiff and way calmer. Try it for a week.",
    },
    {
        "title": "Local Market Haul",
        "content": "Fresh herbs, handmade soap, and a tiny ceramic bowl. Supporting small makers feels so good.",
    },
    {
        "title": "First Time Trying Sushi",
        "content": "I was nervous, but the salmon roll was amazing. Wasabi, however, is a jump scare.",
    },
    {
        "title": "Quote That Keeps Me Going",
        "content": "'Small steps every day add up to big changes.' Writing it here so future me remembers.",
    },
]

# The 44th post - always the oldest (easter egg for the pagination tutorial)
POST_44 = {
    "title": "Fun Fact: This Is My Very First Post",
    "content": "If you scrolled all the way down here, welcome to the beginning! I started this account to share small moments, good food, and random thoughts. Thanks for being here. ",
}

async def clear_existing_data() -> None:
    # Delete profile pictures from local storage
    if PROFILE_PICS_DIR.exists():
        for file in PROFILE_PICS_DIR.iterdir():
            if file.is_file() and file.name != ".gitkeep":
                file.unlink()
        print(f"Deleted profile pictures from {PROFILE_PICS_DIR}")

    # Clear database tables (order respects foreign keys)
    async with AsyncSessionLocal() as db:
        await db.execute(delete(models.Post))
        await db.execute(delete(models.User))
        await db.commit()
    print("Cleared existing data")


async def update_post_dates() -> None:
    now = datetime.now(UTC)

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(models.Post).order_by(models.Post.id))
        posts = result.scalars().all()

        if not posts:
            return

        # First post (POST_44) is the oldest - ~90 days ago
        await db.execute(
            update(models.Post)
            .where(models.Post.id == posts[0].id)
            .values(date_posted=now - timedelta(days=90)),
        )

        # Remaining posts: each ~1.5 days newer than previous
        for i, post in enumerate(posts[1:], start=1):
            days_ago = (len(posts) - i) * 1.5
            hours_offset = (i * 7) % 24
            post_date = now - timedelta(days=days_ago, hours=hours_offset)
            await db.execute(
                update(models.Post)
                .where(models.Post.id == post.id)
                .values(date_posted=post_date),
            )

        await db.commit()
    print("Updated post dates")


async def populate() -> None:
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://localhost",
    ) as client:
        # Clear existing data (local images first, then database)
        await clear_existing_data()

        users: list[dict] = []

        print(f"\nCreating {len(USERS)} users...")
        for user_data in USERS:
            response = await client.post(
                "/api/users",
                json={
                    "username": user_data["username"],
                    "email": user_data["email"],
                    "password": user_data["password"],
                },
            )
            response.raise_for_status()
            user = response.json()
            print(f"  Created: {user['username']}")

            response = await client.post(
                "/api/users/token",
                data={
                    "username": user_data["email"],
                    "password": user_data["password"],
                },
            )
            response.raise_for_status()
            token = response.json()["access_token"]

            if image_name := user_data.get("image"):
                image_path = POPULATE_IMAGES_DIR / image_name
                if image_path.exists():
                    response = await client.patch(
                        f"/api/users/{user['id']}/picture",
                        files={
                            "file": (
                                image_name,
                                image_path.read_bytes(),
                                "image/png",
                            ),
                        },
                        headers={"Authorization": f"Bearer {token}"},
                    )
                    response.raise_for_status()
                    print(f"    Uploaded: {image_name}")

            users.append(
                {"id": user["id"], "username": user["username"], "token": token},
            )

        print(f"\nCreating {len(POSTS) + 1} posts...")

        # First create POST_44 (will become oldest after date update)
        response = await client.post(
            "/api/posts",
            json={"title": POST_44["title"], "content": POST_44["content"]},
            headers={"Authorization": f"Bearer {users[0]['token']}"},
        )
        response.raise_for_status()
        print(f"  Created: '{POST_44['title']}'")

        # Create remaining posts in reverse (last in list = oldest, first = newest)
        for i, post_data in enumerate(reversed(POSTS)):
            user = users[i % len(users)]
            response = await client.post(
                "/api/posts",
                json={
                    "title": post_data["title"],
                    "content": post_data["content"],
                },
                headers={"Authorization": f"Bearer {user['token']}"},
            )
            response.raise_for_status()
            title = post_data["title"]
            print(
                f"  Created: '{title[:50]}...'"
                if len(title) > 50
                else f"  Created: '{title}'",
            )

        print("\nUpdating post dates...")
        await update_post_dates()

    await engine.dispose()

    print("\nDone!")
    print(f"  {len(USERS)} users")
    print(f"  {len(POSTS) + 1} posts")
    print("  Profile pictures saved locally")


if __name__ == "__main__":
    asyncio.run(populate())