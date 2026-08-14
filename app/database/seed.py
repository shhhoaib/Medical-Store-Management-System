import random
from datetime import datetime, timedelta

import bcrypt
from sqlalchemy.orm import Session

from app.database.models import (
    Customer,
    Medicine,
    Purchase,
    PurchaseItem,
    Sale,
    SaleItem,
    Settings,
    Supplier,
    User,
)


def seed_database(session: Session):
    existing_admin = session.query(User).filter_by(username="admin").first()
    if existing_admin:
        return

    password_hash = bcrypt.hashpw("admin123".encode("utf-8"), bcrypt.gensalt()).decode(
        "utf-8"
    )
    admin = User(
        username="admin",
        email="admin@medstore.com",
        password_hash=password_hash,
        role="Admin",
        is_active=True,
    )
    session.add(admin)
    session.flush()

    pharmacist = User(
        username="pharmacist1",
        email="pharmacist@medstore.com",
        password_hash=bcrypt.hashpw(
            "pharm123".encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8"),
        role="Pharmacist",
        is_active=True,
    )
    session.add(pharmacist)

    sales_staff = User(
        username="sales1",
        email="sales@medstore.com",
        password_hash=bcrypt.hashpw(
            "sales123".encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8"),
        role="Sales Staff",
        is_active=True,
    )
    session.add(sales_staff)

    medicines_data = [
        ("Paracetamol", "Acetaminophen", "Panadol", "Pain Relief", "Tablet", "500mg", "Strip"),
        ("Amoxicillin", "Amoxicillin", "Amoxil", "Antibiotics", "Capsule", "500mg", "Strip"),
        ("Omeprazole", "Omeprazole", "Losec", "Gastrointestinal", "Capsule", "20mg", "Strip"),
        ("Metformin", "Metformin HCl", "Glucophage", "Diabetes", "Tablet", "500mg", "Strip"),
        ("Atorvastatin", "Atorvastatin Calcium", "Lipitor", "Cardiovascular", "Tablet", "10mg", "Strip"),
        ("Losartan", "Losartan Potassium", "Cozaar", "Cardiovascular", "Tablet", "50mg", "Strip"),
        ("Salbutamol", "Albuterol", "Ventolin", "Respiratory", "Inhaler", "100mcg/dose", "Bottle"),
        ("Aspirin", "Acetylsalicylic Acid", "Bayer Aspirin", "Pain Relief", "Tablet", "100mg", "Strip"),
        ("Ibuprofen", "Ibuprofen", "Advil", "Pain Relief", "Tablet", "400mg", "Strip"),
        ("Cetirizine", "Cetirizine HCl", "Zyrtec", "Allergy", "Tablet", "10mg", "Strip"),
        ("Amlodipine", "Amlodipine Besylate", "Norvasc", "Cardiovascular", "Tablet", "5mg", "Strip"),
        ("Metronidazole", "Metronidazole", "Flagyl", "Antibiotics", "Tablet", "400mg", "Strip"),
        ("Diclofenac Sodium", "Diclofenac", "Voltaren", "Pain Relief", "Tablet", "50mg", "Strip"),
        ("Ciprofloxacin", "Ciprofloxacin", "Cipro", "Antibiotics", "Tablet", "500mg", "Strip"),
        ("Fluconazole", "Fluconazole", "Diflucan", "Antifungal", "Capsule", "150mg", "Capsule"),
        ("Diazepam", "Diazepam", "Valium", "CNS", "Tablet", "5mg", "Strip"),
        ("Ranitidine", "Ranitidine HCl", "Zantac", "Gastrointestinal", "Tablet", "150mg", "Strip"),
        ("Prednisolone", "Prednisolone", "Deltasone", "Anti-inflammatory", "Tablet", "5mg", "Strip"),
        ("Warfarin", "Warfarin Sodium", "Coumadin", "Cardiovascular", "Tablet", "5mg", "Strip"),
        ("Levothyroxine", "Levothyroxine Sodium", "Synthroid", "Thyroid", "Tablet", "50mcg", "Strip"),
        ("Vitamin C", "Ascorbic Acid", "Cecon", "Vitamins & Supplements", "Tablet", "500mg", "Strip"),
        ("Multivitamin", "Multivitamin", "Centrum", "Vitamins & Supplements", "Tablet", "-", "Bottle"),
        ("Iron Supplement", "Ferrous Sulfate", "Fefol", "Vitamins & Supplements", "Capsule", "200mg", "Strip"),
        ("Calcium Carbonate", "Calcium", "Caltrate", "Vitamins & Supplements", "Tablet", "500mg", "Bottle"),
        ("Omega-3", "Fish Oil", "Seven Seas", "Vitamins & Supplements", "Capsule", "1000mg", "Bottle"),
        ("Vitamin D3", "Cholecalciferol", "D3-50", "Vitamins & Supplements", "Tablet", "50000IU", "Strip"),
        ("Folic Acid", "Folic Acid", "Folvite", "Vitamins & Supplements", "Tablet", "5mg", "Strip"),
        ("Zinc Sulfate", "Zinc", "Zincas", "Vitamins & Supplements", "Tablet", "20mg", "Strip"),
        ("Loratadine", "Loratadine", "Clarityn", "Allergy", "Tablet", "10mg", "Strip"),
        ("Fexofenadine", "Fexofenadine HCl", "Allegra", "Allergy", "Tablet", "120mg", "Strip"),
        ("Montelukast", "Montelukast Sodium", "Singulair", "Respiratory", "Tablet", "10mg", "Strip"),
        ("Budesonide", "Budesonide", "Pulmicort", "Respiratory", "Inhaler", "200mcg/dose", "Bottle"),
        ("Insulin Regular", "Insulin", "Humulin R", "Diabetes", "Injection", "100IU/ml", "Vial"),
        ("Insulin Glargine", "Insulin Glargine", "Lantus", "Diabetes", "Injection", "100IU/ml", "Vial"),
        ("Sitagliptin", "Sitagliptin", "Januvia", "Diabetes", "Tablet", "100mg", "Strip"),
        ("Bisoprolol", "Bisoprolol Fumarate", "Concor", "Cardiovascular", "Tablet", "5mg", "Strip"),
        ("Carvedilol", "Carvedilol", "Coreg", "Cardiovascular", "Tablet", "6.25mg", "Strip"),
        ("Nitroglycerin", "Nitroglycerin", "Nitrostat", "Cardiovascular", "Tablet", "0.5mg", "Bottle"),
        ("Simvastatin", "Simvastatin", "Zocor", "Cardiovascular", "Tablet", "20mg", "Strip"),
        ("Rosuvastatin", "Rosuvastatin Calcium", "Crestor", "Cardiovascular", "Tablet", "10mg", "Strip"),
        ("Esomeprazole", "Esomeprazole", "Nexium", "Gastrointestinal", "Capsule", "40mg", "Strip"),
        ("Domperidone", "Domperidone", "Motilium", "Gastrointestinal", "Tablet", "10mg", "Strip"),
        ("Loperamide", "Loperamide HCl", "Imodium", "Gastrointestinal", "Capsule", "2mg", "Strip"),
        ("Ondansetron", "Ondansetron", "Zofran", "Gastrointestinal", "Tablet", "4mg", "Strip"),
        ("Mebeverine", "Mebeverine HCl", "Colofac", "Gastrointestinal", "Tablet", "135mg", "Strip"),
        ("Clotrimazole", "Clotrimazole", "Canesten", "Antifungal", "Cream", "1%", "Tube"),
        ("Terbinafine", "Terbinafine HCl", "Lamisil", "Antifungal", "Tablet", "250mg", "Strip"),
        ("Acyclovir", "Acyclovir", "Zovirax", "Antiviral", "Tablet", "400mg", "Strip"),
        ("Oseltamivir", "Oseltamivir Phosphate", "Tamiflu", "Antiviral", "Capsule", "75mg", "Strip"),
        ("Azithromycin", "Azithromycin", "Zithromax", "Antibiotics", "Tablet", "500mg", "Strip"),
        ("Levofloxacin", "Levofloxacin", "Levaquin", "Antibiotics", "Tablet", "500mg", "Strip"),
        ("Cephalexin", "Cephalexin", "Keflex", "Antibiotics", "Capsule", "500mg", "Strip"),
        ("Doxycycline", "Doxycycline Hyclate", "Vibramycin", "Antibiotics", "Capsule", "100mg", "Strip"),
        ("Clindamycin", "Clindamycin", "Dalacin C", "Antibiotics", "Capsule", "300mg", "Strip"),
        ("Fluoxetine", "Fluoxetine HCl", "Prozac", "CNS", "Capsule", "20mg", "Strip"),
        ("Sertraline", "Sertraline HCl", "Zoloft", "CNS", "Tablet", "50mg", "Strip"),
        ("Alprazolam", "Alprazolam", "Xanax", "CNS", "Tablet", "0.5mg", "Strip"),
        ("Gabapentin", "Gabapentin", "Neurontin", "CNS", "Capsule", "300mg", "Strip"),
        ("Pregabalin", "Pregabalin", "Lyrica", "CNS", "Capsule", "75mg", "Strip"),
        ("Morphine Sulfate", "Morphine", "MS Contin", "Pain Relief", "Tablet", "30mg", "Strip"),
        ("Tramadol", "Tramadol HCl", "Ultram", "Pain Relief", "Tablet", "50mg", "Strip"),
    ]

    manufacturers = [
        "Pfizer", "GSK", "Novartis", "Sanofi", "Abbott", "Bayer",
        "Johnson & Johnson", "Merck", "Roche", "AstraZeneca",
        "Martin Dow", "Getz Pharma", "Highnoon", "Ferozsons",
        "AGP (Private) Limited", "Searle", "Bosch Pharma", "Platinum Pharmaceuticals",
    ]

    companies = [
        "Abbott Laboratories", "Pfizer Inc.", "Novartis Pharma", "Sanofi Aventis",
        "Bayer Pharmaceuticals", "GSK Consumer Healthcare", "Merck & Co.",
        "Johnson & Johnson", "Roche Pakistan", "AstraZeneca PLC",
        "Martin Dow Pakistan", "Getz Pharma Pakistan", "Highnoon Laboratories",
        "Ferozsons Laboratories", "AGP Limited", "Searle Pakistan",
        "Bosch Pharma", "Platinum Pharmaceuticals",
    ]

    medicines = []
    for i, item in enumerate(medicines_data):
        name, generic, brand, category, dosage_form, strength, unit_type = item
        mfg = random.choice(manufacturers)
        company = random.choice(companies)
        pack_size = random.choice([10, 14, 20, 30, 100])
        price_per_unit = round(random.uniform(2, 50), 2)
        price_per_pack = round(price_per_unit * pack_size, 2)
        purchase_price = round(random.uniform(10, 500), 2)
        sale_price = round(purchase_price * random.uniform(1.2, 2.0), 2)
        quantity = random.randint(20, 500)
        med = Medicine(
            name=name,
            generic_name=generic,
            brand=brand,
            category=category,
            company=company,
            dosage_form=dosage_form,
            strength=strength,
            unit_type=unit_type,
            pack_size=pack_size,
            price_per_unit=price_per_unit,
            price_per_pack=price_per_pack,
            manufacturer=mfg,
            purchase_price=purchase_price,
            sale_price=sale_price,
            discount=round(random.uniform(0, 15), 1),
            quantity=quantity,
            min_stock_level=10,
            reorder_level=5,
            manufacturing_date=datetime.utcnow().date() - timedelta(days=random.randint(30, 365)),
            expiry_date=datetime.utcnow().date() + timedelta(days=random.randint(180, 730)),
            barcode=f"MED{str(i+1).zfill(6)}",
            batch_number=f"BATCH-{random.randint(1000, 9999)}",
            storage_instructions="Store in a cool dry place away from direct sunlight.",
            is_active=True,
        )
        session.add(med)
        medicines.append(med)
    session.flush()

    suppliers_data = [
        ("MediHealth Pharmaceuticals", "+92-21-111-123-456", "info@medihealth.pk",
         "123 Industrial Area, Karachi", "NTN-1234567-1"),
        ("Global Pharma Distributors", "+92-42-111-789-012", "orders@globalpharma.pk",
         "456 Business Avenue, Lahore", "NTN-2345678-2"),
        ("City Drug Company", "+92-51-111-345-678", "sales@citydrug.pk",
         "789 Commerce Road, Islamabad", "NTN-3456789-3"),
        ("Prime Medical Supplies", "+92-91-111-901-234", "contact@primemedical.pk",
         "321 Trade Tower, Peshawar", "NTN-4567890-4"),
        ("HealthCare Logistics", "+92-22-111-567-890", "info@hclogistics.pk",
         "654 Port Road, Karachi", "NTN-5678901-5"),
    ]

    suppliers = []
    for name, contact, email, address, ntn in suppliers_data:
        supplier = Supplier(
            name=name,
            contact_number=contact,
            email=email,
            address=address,
            ntn_number=ntn,
            is_active=True,
        )
        session.add(supplier)
        suppliers.append(supplier)
    session.flush()

    customers_data = [
        ("Ahmed Khan", "+92-300-111-1111", "House 12, Block A, Gulshan, Karachi"),
        ("Fatima Ali", "+92-321-222-2222", "Flat 5, Building 3, Defence, Lahore"),
        ("Muhammad Usman", "+92-333-333-3333", "Street 8, F-10, Islamabad"),
        ("Sana Malik", "+92-345-444-4444", "House 20, Phase 5, DHA, Karachi"),
        ("Bilal Hassan", "+92-334-555-5555", "Apartment 7, G-11, Islamabad"),
    ]

    customers = []
    for name, phone, address in customers_data:
        customer = Customer(
            name=name,
            phone=phone,
            address=address,
            loyalty_points=random.randint(0, 500),
            is_active=True,
        )
        session.add(customer)
        customers.append(customer)
    session.flush()

    for i in range(10):
        customer = random.choice(customers + [None])
        user = random.choice([admin, pharmacist, sales_staff])
        invoice_number = f"INV-{datetime.utcnow().strftime('%Y%m%d')}-{str(i+1).zfill(4)}"

        num_items = random.randint(1, 5)
        selected_meds = random.sample(medicines, min(num_items, len(medicines)))

        subtotal = 0.0
        sale_items = []
        for med in selected_meds:
            qty = random.randint(1, 10)
            unit_price = med.sale_price
            discount = med.discount
            total_price = round((unit_price - (unit_price * discount / 100)) * qty, 2)
            subtotal += total_price
            sale_items.append(
                SaleItem(
                    medicine_id=med.medicine_id,
                    quantity=qty,
                    unit_price=unit_price,
                    discount=discount,
                    total_price=total_price,
                )
            )

        tax_percentage = random.choice([0, 5, 10, 13])
        tax_amount = round(subtotal * tax_percentage / 100, 2)
        discount_amount = round(random.uniform(0, 50), 2)
        total_amount = round(subtotal + tax_amount - discount_amount, 2)
        amount_paid = total_amount
        change_amount = 0.0

        sale = Sale(
            customer_id=customer.customer_id if customer else None,
            user_id=user.user_id,
            invoice_number=invoice_number,
            subtotal=round(subtotal, 2),
            tax_percentage=float(tax_percentage),
            tax_amount=tax_amount,
            discount_amount=discount_amount,
            total_amount=total_amount,
            payment_method=random.choice(["Cash", "Card", "Bank Transfer", "Mobile Wallet"]),
            amount_paid=amount_paid,
            change_amount=change_amount,
            sale_date=datetime.utcnow() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 12)),
            status=random.choice(["Completed", "Completed", "Completed", "Returned"]),
            notes="",
        )
        for item in sale_items:
            sale.items.append(item)
        session.add(sale)

    for i in range(5):
        supplier = random.choice(suppliers)
        user = random.choice([admin, pharmacist])
        po_number = f"PO-{datetime.utcnow().strftime('%Y%m%d')}-{str(i+1).zfill(4)}"

        num_items = random.randint(2, 6)
        selected_meds = random.sample(medicines, min(num_items, len(medicines)))

        total_amount = 0.0
        purchase_items = []
        for med in selected_meds:
            qty = random.randint(20, 200)
            unit_cost = med.purchase_price
            total_cost = round(unit_cost * qty, 2)
            total_amount += total_cost
            purchase_items.append(
                PurchaseItem(
                    medicine_id=med.medicine_id,
                    quantity=qty,
                    unit_cost=unit_cost,
                    total_cost=total_cost,
                )
            )

        status = random.choice(["Received", "Received", "Received", "Pending"])
        received = datetime.utcnow() - timedelta(days=random.randint(1, 15)) if status == "Received" else None
        purchase = Purchase(
            supplier_id=supplier.supplier_id,
            user_id=user.user_id,
            po_number=po_number,
            order_date=datetime.utcnow() - timedelta(days=random.randint(5, 30)),
            received_date=received,
            total_amount=round(total_amount, 2),
            status=status,
            notes="",
        )
        for item in purchase_items:
            purchase.items.append(item)
        session.add(purchase)

    settings_data = {
        "company_name": "Medical Store Management System",
        "company_address": "123 Main Street, City",
        "company_phone": "+92-300-123-4567",
        "company_email": "info@medstore.com",
        "tax_rate": "13",
        "currency": "PKR",
        "low_stock_threshold": "10",
        "expiry_warning_days": "30",
        "enable_notifications": "true",
        "business_hours_start": "09:00",
        "business_hours_end": "21:00",
    }
    for key, value in settings_data.items():
        session.add(Settings(key=key, value=value))

    session.commit()
