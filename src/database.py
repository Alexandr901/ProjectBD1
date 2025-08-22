import os

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

load_dotenv()


def get_db_config():
    return {
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
    }


def create_database():
    """Создание новой базы данных"""
    conn = psycopg2.connect(
        dbname="postgres",
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()

    try:
        cursor.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(os.getenv("DB_NAME")))
        )
    except psycopg2.Error:
        pass
    finally:
        cursor.close()
        conn.close()


def create_tables():
    """Создание таблиц в базе данных"""
    conn = psycopg2.connect(**get_db_config())
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS employers (
            employer_id VARCHAR(20) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            url VARCHAR(255)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS vacancies (
            vacancy_id VARCHAR(20) PRIMARY KEY,
            employer_id VARCHAR(20) REFERENCES employers(employer_id),
            title VARCHAR(255) NOT NULL,
            salary_from INTEGER,
            salary_to INTEGER,
            url VARCHAR(255)
        )
    """
    )

    conn.commit()
    cursor.close()
    conn.close()


def save_data_to_db(employers_data: list, vacancies_data: dict):
    """Сохранение данных в базу данных"""
    conn = psycopg2.connect(**get_db_config())
    cursor = conn.cursor()

    for employer in employers_data:
        cursor.execute(
            """
            INSERT INTO employers (employer_id, name, url)
            VALUES (%s, %s, %s)
            ON CONFLICT (employer_id) DO NOTHING
        """,
            (employer["id"], employer["name"], employer["alternate_url"]),
        )

    for employer_id, vacancies in vacancies_data.items():
        for vacancy in vacancies:
            cursor.execute(
                """
                INSERT INTO vacancies (vacancy_id, employer_id, title, salary_from, salary_to, url)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO NOTHING
            """,
                (
                    vacancy["id"],
                    employer_id,
                    vacancy["name"],
                    vacancy["salary"]["from"] if vacancy["salary"] else None,
                    vacancy["salary"]["to"] if vacancy["salary"] else None,
                    vacancy["alternate_url"],
                ),
            )

    conn.commit()
    cursor.close()
    conn.close()
