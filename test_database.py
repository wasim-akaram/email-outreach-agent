
from database import initialize_db, add_company, get_all_companies

initialize_db()

add_company("Canon", "example@canon.com")

companies = get_all_companies()

for company in companies:
    print(company)
