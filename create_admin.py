import asyncio
import bcrypt
from dotenv import load_dotenv
load_dotenv()

async def seed():
    from app.database import init_db
    from app.models.user import User, UserRole

    await init_db()

    users = [
        # Members
        { "name": "Arjun Sharma",    "email": "arjun@gmail.com",    "password": "arjun123",    "role": UserRole.member },
        { "name": "Priya Nair",      "email": "priya@gmail.com",    "password": "priya123",    "role": UserRole.member },
        { "name": "Rahul Verma",     "email": "rahul@gmail.com",    "password": "rahul123",    "role": UserRole.member },
        { "name": "Sneha Patel",     "email": "sneha@gmail.com",    "password": "sneha123",    "role": UserRole.member },
        { "name": "Vikram Singh",    "email": "vikram@gmail.com",   "password": "vikram123",   "role": UserRole.member },
        { "name": "Meena Iyer",      "email": "meena@gmail.com",    "password": "meena123",    "role": UserRole.member },
        { "name": "Karthik Raja",    "email": "karthik@gmail.com",  "password": "karthik123",  "role": UserRole.member },
        { "name": "Divya Menon",     "email": "divya@gmail.com",    "password": "divya123",    "role": UserRole.member },
        { "name": "Suresh Kumar",    "email": "suresh@gmail.com",   "password": "suresh123",   "role": UserRole.member },
        { "name": "Ananya Reddy",    "email": "ananya@gmail.com",   "password": "ananya123",   "role": UserRole.member },
        { "name": "Aditya Kapoor",   "email": "aditya@gmail.com",   "password": "aditya123",   "role": UserRole.member },
        { "name": "Bhavana Krishnan","email": "bhavana@gmail.com",  "password": "bhavana123",  "role": UserRole.member },
        { "name": "Chirag Mehta",    "email": "chirag@gmail.com",   "password": "chirag123",   "role": UserRole.member },
        { "name": "Deepika Suresh",  "email": "deepika@gmail.com",  "password": "deepika123",  "role": UserRole.member },
        { "name": "Eashwar Pillai",  "email": "eashwar@gmail.com",  "password": "eashwar123",  "role": UserRole.member },
        { "name": "Fathima Banu",    "email": "fathima@gmail.com",  "password": "fathima123",  "role": UserRole.member },
        { "name": "Ganesh Babu",     "email": "ganesh@gmail.com",   "password": "ganesh123",   "role": UserRole.member },
        { "name": "Harini Selvam",   "email": "harini@gmail.com",   "password": "harini123",   "role": UserRole.member },
        { "name": "Imran Khan",      "email": "imran@gmail.com",    "password": "imran123",    "role": UserRole.member },
        { "name": "Janani Rajan",    "email": "janani@gmail.com",   "password": "janani123",   "role": UserRole.member },
        { "name": "Kiran Bose",      "email": "kiran@gmail.com",    "password": "kiran123",    "role": UserRole.member },
        { "name": "Lavanya Mohan",   "email": "lavanya@gmail.com",  "password": "lavanya123",  "role": UserRole.member },
        { "name": "Mithun Das",      "email": "mithun@gmail.com",   "password": "mithun123",   "role": UserRole.member },
        { "name": "Nandini Rao",     "email": "nandini@gmail.com",  "password": "nandini123",  "role": UserRole.member },
        { "name": "Om Prakash",      "email": "om@gmail.com",       "password": "om12345",     "role": UserRole.member },
        { "name": "Pooja Venkat",    "email": "pooja@gmail.com",    "password": "pooja123",    "role": UserRole.member },
        { "name": "Qadir Hussain",   "email": "qadir@gmail.com",    "password": "qadir123",    "role": UserRole.member },
        { "name": "Ramya Chandran",  "email": "ramya@gmail.com",    "password": "ramya123",    "role": UserRole.member },
        { "name": "Siva Balaji",     "email": "siva@gmail.com",     "password": "siva1234",    "role": UserRole.member },
        { "name": "Tharani Murugan", "email": "tharani@gmail.com",  "password": "tharani123",  "role": UserRole.member },

        # Trainers
        { "name": "Ravi Teja",         "email": "ravi.trainer@gym.com",    "password": "ravi1234",    "role": UserRole.trainer },
        { "name": "Lakshmi Priya",     "email": "lakshmi.trainer@gym.com", "password": "lakshmi123",  "role": UserRole.trainer },
        { "name": "Manoj Fitness",     "email": "manoj.trainer@gym.com",   "password": "manoj123",    "role": UserRole.trainer },
        { "name": "Kavitha Strength",  "email": "kavitha.trainer@gym.com", "password": "kavitha123",  "role": UserRole.trainer },
        { "name": "Deepak Yoga",       "email": "deepak.trainer@gym.com",  "password": "deepak123",   "role": UserRole.trainer },
        { "name": "Sunita Cardio",     "email": "sunita.trainer@gym.com",  "password": "sunita123",   "role": UserRole.trainer },
        { "name": "Ajay Powerlifter",  "email": "ajay.trainer@gym.com",    "password": "ajay1234",    "role": UserRole.trainer },
        { "name": "Nithya HIIT",       "email": "nithya.trainer@gym.com",  "password": "nithya123",   "role": UserRole.trainer },
        { "name": "Prasad Zumba",      "email": "prasad.trainer@gym.com",  "password": "prasad123",   "role": UserRole.trainer },
        { "name": "Rekha Pilates",     "email": "rekha.trainer@gym.com",   "password": "rekha123",    "role": UserRole.trainer },
    ]

    created = 0
    skipped = 0

    for u in users:
        existing = await User.find_one(User.email == u["email"])
        if existing:
            # Update password hash to real one
            hashed = bcrypt.hashpw(u["password"].encode(), bcrypt.gensalt()).decode()
            await existing.set({"hashed_password": hashed})
            print(f"  ✅ Updated: {u['email']}")
            skipped += 1
        else:
            hashed = bcrypt.hashpw(u["password"].encode(), bcrypt.gensalt()).decode()
            user = User(
                name=u["name"],
                email=u["email"],
                hashed_password=hashed,
                role=u["role"]
            )
            await user.insert()
            print(f"  ✨ Created: {u['email']}")
            created += 1

    print(f"\n✅ Done! Created: {created} | Updated: {skipped}")

asyncio.run(seed())