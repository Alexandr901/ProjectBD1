import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()


class DBManager:
    """Класс для управления данными в БД PostgreSQL"""

    def __init__(self):
        self.conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
        )

    def get_companies_and_vacancies_count(self) -> list:
        """Получает список компаний и количество вакансий"""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT e.name, COUNT(v.vacancy_id)
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.name
            """
            )
            return cur.fetchall()

    def get_all_vacancies(self) -> list:
        """Получает все вакансии с указанием компании"""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT e.name, v.title, v.salary_from, v.salary_to, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
            """
            )
            return cur.fetchall()

    def get_avg_salary(self) -> float:
        """Получает среднюю зарплату по вакансиям"""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT AVG((salary_from + salary_to)/2)
                FROM vacancies
                WHERE salary_from IS NOT NULL AND salary_to IS NOT NULL
            """
            )
            return round(cur.fetchone()[0], 2)

    def get_vacancies_with_higher_salary(self) -> list:
        """Получает вакансии с зарплатой выше средней"""
        avg_salary = self.get_avg_salary()
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM vacancies
                WHERE (salary_from + salary_to)/2 > %s
            """,
                (avg_salary,),
            )
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> list:
        """Получает вакансии по ключевому слову"""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM vacancies
                WHERE title ILIKE %s
            """,
                (f"%{keyword}%",),
            )
            return cur.fetchall()

    def close_connection(self):
        """Закрывает соединение с БД"""
        self.conn.close()
