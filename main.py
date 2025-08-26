from src import hh_api, database
from src.db_manager import DBManager

# ID компаний с HH.ru
COMPANY_IDS = [
    '1740',  # Яндекс
    '15478',  # VK
    '78638',  # Тинькофф
    '3529',  # Сбер
    '39305',  # Газпром нефть
    '41862',  # Ozon
    '3776',  # МТС
    '1373',  # Аэрофлот
    '4934',  # Билайн
    '1122462'  # СберТех
]


def main():
    # Создание БД и таблиц
    database.create_database()
    database.create_tables()

    # Сбор данных
    employers_data = []
    vacancies_data = {}

    for company_id in COMPANY_IDS:
        employer = hh_api.get_employer_data(company_id)
        employers_data.append(employer)

        vacancies = hh_api.get_vacancies_data(company_id)
        vacancies_data[company_id] = vacancies

    # Сохранение данных в БД
    database.save_data_to_db(employers_data, vacancies_data)

    # Работа с пользователем
    db_manager = DBManager()

    while True:
        print("\nВыберите действие:")
        print("1. Список компаний и количество вакансий")
        print("2. Список всех вакансий")
        print("3. Средняя зарплата")
        print("4. Вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("0. Выход")

        choice = input("> ")

        if choice == '1':
            companies = db_manager.get_companies_and_vacancies_count()
            for company in companies:
                print(f"{company[0]}: {company[1]} вакансий")

        elif choice == '2':
            vacancies = db_manager.get_all_vacancies()
            for vac in vacancies:
                salary = f"{vac[2] or '?'} - {vac[3] or '?'}"
                print(f"{vac[0]}: {vac[1]}, Зарплата: {salary}, URL: {vac[4]}")

        elif choice == '3':
            avg_salary = db_manager.get_avg_salary()
            print(f"Средняя зарплата: {avg_salary}")


        elif choice == '4':
            vacancies = db_manager.get_vacancies_with_higher_salary()
            for vac in vacancies:
                salary_from = vac[3] if vac[3] else 'не указана'
                salary_to = vac[4] if vac[4] else 'не указана'
                salary = f"{salary_from} - {salary_to}"
                print(f"{vac[2]}, Зарплата: {salary}, URL: {vac[5]}")


        elif choice == '5':
            keyword = input("Введите ключевое слово: ")
            vacancies = db_manager.get_vacancies_with_keyword(keyword)
            for vac in vacancies:
                print(f"{vac[2]}, URL: {vac[5]}")

        elif choice == '0':
            db_manager.close_connection()
            break


if __name__ == "__main__":
    main()
