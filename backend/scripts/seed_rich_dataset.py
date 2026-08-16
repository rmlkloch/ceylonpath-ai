import os
import sys

# Add the parent directory to sys.path to allow imports from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, Base
from app.models.location import Location

def seed_database():
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Clear existing data
    db.query(Location).delete()
    db.commit()
    
    locations = [
        # Religious & Cultural
        {"name": "Temple of the Tooth", "latitude": 7.2936, "longitude": 80.6413, "category": "Religious & Cultural", "description": "The Sri Dalada Maligawa, or Temple of the Sacred Tooth Relic, is located in the royal palace complex of the former Kingdom of Kandy. It houses the relic of the tooth of the Buddha, a highly venerated symbol of sovereignty."},
        {"name": "Ruwanweli Maha Seya", "latitude": 8.3503, "longitude": 80.3965, "category": "Religious & Cultural", "description": "A hemispherical stupa in Anuradhapura, built by King Dutugemunu in 140 BC. It is one of the world's tallest ancient monuments and holds significant relics of the Buddha."},
        {"name": "Nallur Kandaswamy Kovil", "latitude": 9.6744, "longitude": 80.0308, "category": "Religious & Cultural", "description": "One of the most significant Hindu temples in Jaffna district. The original temple was founded in 948 AD and later rebuilt; it remains a vibrant center of Shaiva worship and culture."},
        {"name": "Dambulla Cave Temple", "latitude": 7.8566, "longitude": 80.6485, "category": "Religious & Cultural", "description": "The largest and best-preserved cave temple complex in Sri Lanka, dating back to the 1st century BC. It contains over 150 stunning statues of Buddha and extensive mural paintings."},
        {"name": "Kelaniya Raja Maha Vihara", "latitude": 6.9535, "longitude": 79.9161, "category": "Religious & Cultural", "description": "A sacred Buddhist temple near Colombo, believed to have been visited by Buddha during his third visit to Sri Lanka. The temple features magnificent 20th-century murals by Solias Mendis."},
        
        # Beaches & Coastal
        {"name": "Mirissa Beach", "latitude": 5.9482, "longitude": 80.4616, "category": "Beaches & Coastal", "description": "A picturesque crescent-shaped beach famous for its lively atmosphere, surfing, and exceptional whale watching opportunities in the warm Indian Ocean waters."},
        {"name": "Nilaveli Beach", "latitude": 8.6811, "longitude": 81.1895, "category": "Beaches & Coastal", "description": "A pristine stretch of white sandy beach on the East Coast near Trincomalee. It offers tranquil waters perfect for snorkeling, especially around nearby Pigeon Island."},
        {"name": "Bentota Beach", "latitude": 6.4259, "longitude": 79.9961, "category": "Beaches & Coastal", "description": "A premier coastal destination known for its broad golden sands and the calm waters of the Bentota River estuary, making it a hub for water sports and luxury resorts."},
        {"name": "Arugam Bay", "latitude": 5.8450, "longitude": 81.8268, "category": "Beaches & Coastal", "description": "Internationally renowned as one of the best surfing destinations in the world. It features a laid-back vibe with consistent point breaks drawing surfers globally."},
        {"name": "Goyambokka Beach", "latitude": 6.0177, "longitude": 80.7844, "category": "Beaches & Coastal", "description": "A secluded, rocky cove near Tangalle, favored for its tranquil, untouched beauty, swinging palm trees, and pristine swimming conditions."},
        
        # Wildlife & Sanctuaries
        {"name": "Yala National Park", "latitude": 6.3688, "longitude": 81.5161, "category": "Wildlife & Sanctuaries", "description": "The second-largest national park in Sri Lanka, globally renowned for its high density of Sri Lankan leopards, majestic elephants, and diverse birdlife."},
        {"name": "Wilpattu National Park", "latitude": 8.4411, "longitude": 80.0033, "category": "Wildlife & Sanctuaries", "description": "Sri Lanka's largest national park, known for its unique 'villus' (natural lakes). It offers excellent sightings of leopards, sloth bears, and crocodiles in a dense forest setting."},
        {"name": "Minneriya National Park", "latitude": 8.0163, "longitude": 80.8242, "category": "Wildlife & Sanctuaries", "description": "Famous for the 'Gathering', where hundreds of Asian elephants congregate around the Minneriya tank during the dry season, creating a spectacular wildlife event."},
        {"name": "Udawalawe National Park", "latitude": 6.4357, "longitude": 80.8872, "category": "Wildlife & Sanctuaries", "description": "Established as a sanctuary for wild animals displaced by the construction of the Udawalawe Reservoir, this park is highly celebrated for its large population of Asian elephants."},
        {"name": "Sinharaja Forest Reserve", "latitude": 6.4276, "longitude": 80.4072, "category": "Wildlife & Sanctuaries", "description": "A UNESCO World Heritage site and a biodiversity hotspot. It is the country's last viable area of primary tropical rainforest, boasting immense endemism in flora and fauna."},
        
        # Heritage & Fortresses
        {"name": "Sigiriya Rock Fortress", "latitude": 7.9570, "longitude": 80.7603, "category": "Heritage & Fortresses", "description": "An ancient palace and fortress built by King Kasyapa (477–495 CE) atop a massive column of rock. It is famous for its advanced water gardens and vibrant frescoes."},
        {"name": "Galle Dutch Fort", "latitude": 6.0264, "longitude": 80.2173, "category": "Heritage & Fortresses", "description": "A fortified city built by the Portuguese in 1588 and extensively fortified by the Dutch during the 17th century. It stands as an architectural blend of European and South Asian traditions."},
        {"name": "Yapahuwa Kingdom", "latitude": 7.8282, "longitude": 80.3015, "category": "Heritage & Fortresses", "description": "A massive granite rock rising abruptly from the surrounding plain, serving as the capital of Sri Lanka in the 13th century. It features a spectacular ornamental stairway leading to the former palace."},
        {"name": "Polonnaruwa Vatadage", "latitude": 7.9472, "longitude": 81.0017, "category": "Heritage & Fortresses", "description": "An ancient circular relic house built for the protection of a stupa. Originating from the Polonnaruwa Kingdom, it is celebrated for its intricate stone carvings and guard stones."},
        {"name": "Pidurangala Rock", "latitude": 7.9654, "longitude": 80.7634, "category": "Heritage & Fortresses", "description": "A towering rock formation near Sigiriya featuring an ancient cave temple. It offers stunning panoramic views of the surrounding landscape and the neighboring Sigiriya fortress."},
        
        # Nature, Lakes & Peaks
        {"name": "Nine Arches Bridge", "latitude": 6.8767, "longitude": 81.0526, "category": "Nature, Lakes & Peaks", "description": "An iconic viaduct bridge near Ella, constructed entirely out of brick, rock, and cement without any steel. It is a masterpiece of colonial-era railway architecture surrounded by lush tea fields."},
        {"name": "Ambuluwawa Biodiversity Complex", "latitude": 7.1432, "longitude": 80.5694, "category": "Nature, Lakes & Peaks", "description": "A multi-religious sanctuary built atop a mountain near Gampola. Its defining feature is a towering, spiraling stupa-like structure offering breathtaking 360-degree views."},
        {"name": "Gregory Lake", "latitude": 6.9583, "longitude": 80.7761, "category": "Nature, Lakes & Peaks", "description": "A picturesque reservoir located in the heart of Nuwara Eliya, constructed during the British colonial period. It remains a popular spot for boating and leisurely picnics."},
        {"name": "Sembuwatta Lake", "latitude": 7.4245, "longitude": 80.6865, "category": "Nature, Lakes & Peaks", "description": "A man-made lake created from abandoned tea estates in the Elkaduwa region. It is enveloped by mist-covered pine forests, offering a serene and beautiful retreat."},
        {"name": "Diyaluma Falls", "latitude": 6.7303, "longitude": 81.0315, "category": "Nature, Lakes & Peaks", "description": "Sri Lanka's second highest waterfall, standing at 220 meters. It features multiple natural pools at its summit, providing thrilling spots for swimming with sweeping valley views."},
        
        # Hidden Gems
        {"name": "Madu Ganga Mangroves", "latitude": 6.2917, "longitude": 80.0577, "category": "Hidden Gems", "description": "A complex coastal wetland ecosystem located in the Galle District. A boat safari through the mangroves reveals rich biodiversity and traditional cinnamon peeling practices."},
        {"name": "Belilena Cave", "latitude": 7.0145, "longitude": 80.4131, "category": "Hidden Gems", "description": "A significant archaeological cave site near Kitulgala, yielding fossil remains of the prehistoric 'Balangoda Man' dating back over 30,000 years."},
        {"name": "Idalgashinna Peak", "latitude": 6.7820, "longitude": 80.9168, "category": "Hidden Gems", "description": "A scenic vantage point characterized by steep drops and a picturesque railway station. It often sits above the clouds, providing surreal and moody atmospheric views."},
        {"name": "Unu Diya Ulpath", "latitude": 7.3168, "longitude": 81.0253, "category": "Hidden Gems", "description": "Natural hot water springs located in Maha Oya. These geothermal springs are believed by locals to possess therapeutic and healing properties."},
        {"name": "Ritigala Forest Monastery", "latitude": 8.1189, "longitude": 80.6558, "category": "Hidden Gems", "description": "An ancient Buddhist monastery nestled deep within a nature reserve. The site contains extensive stone ruins and paved pathways reflecting a history of extreme asceticism."},
        {"name": "Horton Plains", "latitude": 6.8041, "longitude": 80.8062, "category": "Nature, Lakes & Peaks", "description": "A protected national park known for its montane grassland and cloud forest, featuring the famous 'World's End' precipice and Baker's Falls."},
        {"name": "Knuckles Mountain Range", "latitude": 7.4334, "longitude": 80.7712, "category": "Nature, Lakes & Peaks", "description": "A major eco-tourism site offering challenging hiking trails, isolated villages, and breathtaking landscapes, getting its name from its resemblance to a clenched fist."},
        {"name": "Pinnawala Elephant Orphanage", "latitude": 7.3013, "longitude": 80.3872, "category": "Wildlife & Sanctuaries", "description": "Established to care for unweaned wild elephants found wandering in the forests. It has since become a major conservation and breeding center."},
        {"name": "Adam's Peak", "latitude": 6.8096, "longitude": 80.4994, "category": "Nature, Lakes & Peaks", "description": "A 2,243m tall conical mountain venerated across multiple religions for the 'sacred footprint' near the summit. The strenuous night climb is a major pilgrimage."},
        {"name": "Koneswaram Temple", "latitude": 8.5833, "longitude": 81.2333, "category": "Religious & Cultural", "description": "A classical medieval Hindu temple complex located on Swami Rock in Trincomalee. It offers panoramic coastal views and rich mythological history."}
    ]
    
    for loc_data in locations:
        loc = Location(
            name=loc_data["name"],
            latitude=loc_data["latitude"],
            longitude=loc_data["longitude"],
            category=loc_data["category"],
            description=loc_data["description"],
            is_verified=True,
            sensitivity_level="Low"
        )
        db.add(loc)
        
    db.commit()
    db.close()
    
    print(f"Successfully seeded {len(locations)} verified locations to the database.")

if __name__ == "__main__":
    seed_database()
