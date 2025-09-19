import pandas as pd
import json
from datetime import datetime
from .models import db, Cryptocurrency, CryptoPrice, Event
import xml.etree.ElementTree as ET



def import_events_from_json(filepath):
    db.session.query(Event).delete()
    db.session.commit()

    with open(filepath, 'r', encoding='utf-8') as f:
        events = json.load(f)

    for item in events:
        event = Event(
            title=item['title'],
            category=item['category'],
            date=datetime.strptime(item['date'], "%Y-%m-%d").date()
        )
        db.session.add(event)

    db.session.commit()

def export_events_to_json(filepath):
    events = Event.query.all()
    data = []
    for e in events:
        data.append({
            "title": e.title,
            "category": e.category,
            "date": e.date.isoformat()
        })
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def export_events_to_xml(filepath):
    events = Event.query.all()
    root = ET.Element("events")
    for e in events:
        event_el = ET.SubElement(root, "event")
        ET.SubElement(event_el, "title").text = e.title
        ET.SubElement(event_el, "category").text = e.category
        ET.SubElement(event_el, "date").text = e.date.isoformat()
    tree = ET.ElementTree(root)
    tree.write(filepath, encoding="utf-8", xml_declaration=True)

def import_events_from_xml(filepath):
    db.session.query(Event).delete()
    db.session.commit()

    tree = ET.parse(filepath)
    root = tree.getroot()

    for event_el in root.findall("event"):
        title = event_el.find("title").text
        category = event_el.find("category").text
        date_text = event_el.find("date").text

        event = Event(
            title=title,
            category=category,
            date=datetime.strptime(date_text, "%Y-%m-%d").date()
        )
        db.session.add(event)

    db.session.commit()

def import_cryptos_from_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    for item in data["cryptocurrencies"]["cryptocurrency"]:
        name = item["@name"]
        crypto = Cryptocurrency.query.filter_by(name=name).first()
        if not crypto:
            crypto = Cryptocurrency(name=name)
            db.session.add(crypto)
            db.session.commit()

        for day in item["day"]:
            date = datetime.strptime(day["snapped_at"].split(" ")[0], "%Y-%m-%d").date()
            price = float(day["price"])
            existing = CryptoPrice.query.filter_by(crypto_id=crypto.id, date=date).first()
            if not existing:
                price_entry = CryptoPrice(crypto_id=crypto.id, date=date, price_usd=price)
                db.session.add(price_entry)

    db.session.commit()

def import_cryptos_from_xml(filepath):
    tree = ET.parse(filepath)
    root = tree.getroot()

    for crypto_el in root.findall(".//cryptocurrency"):
        name = crypto_el.attrib.get("name")
        crypto = Cryptocurrency.query.filter_by(name=name).first()
        if not crypto:
            crypto = Cryptocurrency(name=name)
            db.session.add(crypto)
            db.session.commit()

        for day_el in crypto_el.findall("day"):
            date_text = day_el.find("snapped_at").text
            date = datetime.strptime(date_text.split(" ")[0], "%Y-%m-%d").date()
            price = float(day_el.find("price").text)
            existing = CryptoPrice.query.filter_by(crypto_id=crypto.id, date=date).first()
            if not existing:
             price_entry = CryptoPrice(crypto_id=crypto.id, date=date, price_usd=price)
             db.session.add(price_entry)

    db.session.commit()
    

def add_event_to_db(title: str, category: str, date_str: str):
    if not title or not category or not date_str:
        raise ValueError("Brakuje wymaganych danych")

    try:
        date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Niepoprawny format daty")

    new_event = Event(title=title, category=category, date=date)
    db.session.add(new_event)
    db.session.commit()
    return new_event

 