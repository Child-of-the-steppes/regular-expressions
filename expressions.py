import csv
import re

PHONE_PATTERN = re.compile(
    r"(\+7|8)?\s*"
    r"\(?(\d{3})\)?[\s-]*"
    r"(\d{3})[\s-]*"
    r"(\d{2})[\s-]*"
    r"(\d{2})"
    r"(?:\s*\(?(доб\.)\s*(\d+)\)?)?"
)


def normalize_name(contact_row):
    """Normalize lastname, firstname and surname."""
    full_name = " ".join(contact_row[:3]).strip()
    name_parts = full_name.split()

    while len(name_parts) < 3:
        name_parts.append("")

    return tuple(name_parts[:3])


def normalize_phone(phone):
    """Convert phone number to +7(999)999-99-99 format."""
    if not phone.strip():
        return ""

    match = PHONE_PATTERN.search(phone)
    if not match:
        return phone

    # Собираем базовый номер
    formatted_phone = f"+7({match.group(2)}){match.group(3)}-{match.group(4)}-{match.group(5)}"
    
    # Если есть добавочный номер, приклеиваем его в нужном формате
    if match.group(6) and match.group(7):
        formatted_phone += f" доб.{match.group(7)}"
        
    return formatted_phone


def merge_contacts(contacts):
    """Merge duplicate contacts by lastname and firstname."""
    merged_contacts = {}

    for contact in contacts:
        key = (contact[0], contact[1])

        if key not in merged_contacts:
            merged_contacts[key] = contact[:]
        else:
            existing_contact = merged_contacts[key]
            # Исправлено: использование enumerate вместо range(len())
            for index, item in enumerate(contact):
                existing_contact[index] = existing_contact[index] or item

    return list(merged_contacts.values())


with open("phonebook_raw.csv", encoding="utf-8") as file:
    rows = csv.reader(file, delimiter=",")
    contacts_list = list(rows)

header = contacts_list[0]
contacts_data = contacts_list[1:]

processed_contacts = []

for contact in contacts_data:
    lastname, firstname, surname = normalize_name(contact)

    organization = contact[3]
    position = contact[4]
    phone = normalize_phone(contact[5])
    email = contact[6]

    processed_contacts.append([
        lastname,
        firstname,
        surname,
        organization,
        position,
        phone,
        email
    ])

merged_contacts = merge_contacts(processed_contacts)
final_contacts = [header] + merged_contacts

with open(
    "phonebook.csv",
    "w",
    encoding="utf-8",
    newline=""
) as file:
    datawriter = csv.writer(file, delimiter=",")
    datawriter.writerows(final_contacts)