import json
from models.database import SessionLocal, Base, engine, HCP, Interaction, Product
from datetime import date, datetime, timedelta


def seed_database():
    """Seed the database with sample HCPs, products, and interactions."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Check if already seeded
        if db.query(HCP).count() > 0:
            print("Database already seeded.")
            return

        # ─── Products ────────────────────────────────────────────────
        products = [
            Product(name="Cardivex", category="Cardiology", description="ACE Inhibitor for hypertension", indication="Hypertension, Heart Failure"),
            Product(name="Nexavar", category="Oncology", description="Multikinase inhibitor", indication="Liver cancer, Kidney cancer"),
            Product(name="Diabecon Pro", category="Diabetes", description="DPP-4 inhibitor", indication="Type 2 Diabetes"),
            Product(name="Neuraplex", category="Neurology", description="SSRI for depression and anxiety", indication="Major Depression, GAD"),
            Product(name="Respivax", category="Respiratory", description="ICS/LABA combination inhaler", indication="COPD, Asthma"),
        ]
        for p in products:
            db.add(p)

        # ─── HCPs ────────────────────────────────────────────────────
        hcps_data = [
            HCP(name="Dr. Priya Sharma", specialization="Cardiologist", hospital="Apollo Hospitals", city="Mumbai", email="priya.sharma@apollo.com", phone="+91-9876543210", prescribing_level="high", npi_number="NPI001"),
            HCP(name="Dr. Rajesh Patel", specialization="Oncologist", hospital="Tata Memorial Hospital", city="Mumbai", email="rajesh.patel@tatamemorial.com", phone="+91-9876543211", prescribing_level="high", npi_number="NPI002"),
            HCP(name="Dr. Anita Menon", specialization="Endocrinologist", hospital="Fortis Healthcare", city="Delhi", email="anita.menon@fortis.com", phone="+91-9876543212", prescribing_level="medium", npi_number="NPI003"),
            HCP(name="Dr. Vikram Singh", specialization="Neurologist", hospital="AIIMS Delhi", city="Delhi", email="vikram.singh@aiims.edu", phone="+91-9876543213", prescribing_level="high", npi_number="NPI004"),
            HCP(name="Dr. Kavitha Reddy", specialization="Pulmonologist", hospital="Narayana Health", city="Bangalore", email="kavitha.reddy@narayana.com", phone="+91-9876543214", prescribing_level="medium", npi_number="NPI005"),
            HCP(name="Dr. Suresh Kumar", specialization="General Physician", hospital="Manipal Hospital", city="Bangalore", email="suresh.kumar@manipal.com", phone="+91-9876543215", prescribing_level="low", npi_number="NPI006"),
            HCP(name="Dr. Meera Nair", specialization="Cardiologist", hospital="Amrita Institute", city="Kochi", email="meera.nair@amrita.edu", phone="+91-9876543216", prescribing_level="medium", npi_number="NPI007"),
            HCP(name="Dr. Arun Gupta", specialization="Diabetologist", hospital="Max Healthcare", city="Delhi", email="arun.gupta@max.com", phone="+91-9876543217", prescribing_level="high", npi_number="NPI008"),
        ]
        for h in hcps_data:
            db.add(h)

        db.commit()

        # ─── Interactions ─────────────────────────────────────────────
        hcps = db.query(HCP).all()
        hcp_map = {h.name: h.id for h in hcps}

        interactions = [
            Interaction(
                hcp_id=hcp_map["Dr. Priya Sharma"],
                rep_name="Rahul Mehta",
                interaction_type="in_person",
                products_discussed=json.dumps(["Cardivex"]),
                discussion_summary="Dr. Sharma showed strong interest in Cardivex for her hypertension patients. She requested clinical trial data and was impressed by the side-effect profile.",
                sentiment="positive",
                concerns_raised="Wants to see long-term efficacy data",
                samples_provided=json.dumps(["Cardivex 5mg x10"]),
                follow_up_date=date.today() + timedelta(days=7),
                follow_up_notes="Send Phase 3 clinical trial PDF and schedule lunch meeting",
                raw_notes="Met Dr Sharma at Apollo. She seemed very interested. Showed her the brochure. She asked about long term data. Gave samples.",
                location="Apollo Hospitals, Mumbai",
                duration_minutes=25,
            ),
            Interaction(
                hcp_id=hcp_map["Dr. Rajesh Patel"],
                rep_name="Priya Desai",
                interaction_type="phone",
                products_discussed=json.dumps(["Nexavar"]),
                discussion_summary="Brief phone call with Dr. Patel regarding Nexavar for hepatocellular carcinoma patients. He mentioned awareness of competing products.",
                sentiment="neutral",
                concerns_raised="Comparing with competitor Sorafenib pricing",
                samples_provided=json.dumps([]),
                follow_up_date=date.today() + timedelta(days=14),
                follow_up_notes="Send cost-effectiveness analysis vs Sorafenib",
                raw_notes="Called Dr Patel. He knows about sorafenib. Want to compare costs. Neutral about Nexavar.",
                location="Phone",
                duration_minutes=12,
            ),
            Interaction(
                hcp_id=hcp_map["Dr. Anita Menon"],
                rep_name="Rahul Mehta",
                interaction_type="in_person",
                products_discussed=json.dumps(["Diabecon Pro"]),
                discussion_summary="Positive meeting with Dr. Menon about Diabecon Pro. She has a large Type 2 diabetes patient base and is looking for alternatives to current DPP-4 inhibitors.",
                sentiment="positive",
                concerns_raised="Reimbursement coverage for patients",
                samples_provided=json.dumps(["Diabecon Pro 50mg x20"]),
                follow_up_date=date.today() + timedelta(days=5),
                follow_up_notes="Check with insurance team about reimbursement and bring updated formulary",
                raw_notes="Great visit with Dr Menon. She has lots of diabetic patients. Very interested but concerned about insurance coverage for patients.",
                location="Fortis Healthcare, Delhi",
                duration_minutes=30,
            ),
            Interaction(
                hcp_id=hcp_map["Dr. Vikram Singh"],
                rep_name="Sneha Joshi",
                interaction_type="virtual",
                products_discussed=json.dumps(["Neuraplex"]),
                discussion_summary="Virtual meeting regarding Neuraplex for treatment-resistant depression. Dr. Singh expressed concerns about patient monitoring requirements.",
                sentiment="neutral",
                concerns_raised="Patient monitoring requirements and titration protocol",
                samples_provided=json.dumps([]),
                follow_up_date=date.today() + timedelta(days=10),
                follow_up_notes="Share patient monitoring guidelines and titration chart",
                raw_notes="Online meeting with Dr Singh. He is worried about monitoring. Wants clear protocols.",
                location="Zoom",
                duration_minutes=20,
            ),
            Interaction(
                hcp_id=hcp_map["Dr. Kavitha Reddy"],
                rep_name="Arjun Rao",
                interaction_type="in_person",
                products_discussed=json.dumps(["Respivax"]),
                discussion_summary="Dr. Reddy was enthusiastic about Respivax for COPD patients. She currently prescribes a competing inhaler but is open to switching for certain patient profiles.",
                sentiment="positive",
                concerns_raised="Device training for elderly patients",
                samples_provided=json.dumps(["Respivax Inhaler x5"]),
                follow_up_date=date.today() + timedelta(days=3),
                follow_up_notes="Arrange device training session for her nursing staff",
                raw_notes="Visited Dr Reddy at Narayana. She liked Respivax. Elderly patients might have trouble with device. Wants training.",
                location="Narayana Health, Bangalore",
                duration_minutes=35,
            ),
        ]

        for inter in interactions:
            db.add(inter)

        db.commit()
        print("[SUCCESS] Database seeded successfully with sample data!")
        print(f"  - {len(hcps_data)} HCPs added")
        print(f"  - {len(products)} Products added")
        print(f"  - {len(interactions)} Interactions added")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
