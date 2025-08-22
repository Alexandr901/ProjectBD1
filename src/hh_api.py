import requests


def get_employer_data(employer_id: str) -> dict:
    """Получение данных о компании по API HH.ru"""
    url = f"https://api.hh.ru/employers/{employer_id}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def get_vacancies_data(employer_id: str) -> list:
    """Получение вакансий компании по API HH.ru"""
    url = f"https://api.hh.ru/vacancies?employer_id={employer_id}&per_page=100"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()["items"]
