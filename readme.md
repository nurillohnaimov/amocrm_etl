# AmoCRM to PostgreSQL ETL Pipeline (Apache Airflow)

Ushbu loyiha **amoCRM API** dan ma'lumotlarni avtomatik ravishda yuklab olib, **PostgreSQL** ma'lumotlar bazasiga joylashtiruvchi kunlik ETL (Extract, Transform, Load) pipeline hisoblanadi. Loyiha **Docker** va **Apache Airflow** yordamida avtomatlashtirilgan.

## Asosiy imkoniyatlar
- **Extract:** amoCRM API orqali `leads`, `contacts`, `companies` va ularning qo'shimcha maydonlarini (`contact_fields`, `company_fields`) yuklab olish.
- **Load:** Ma'lumotlarni PostgreSQL bazasidagi tegishli jadvallarga saqlash.
- **Orchestration:** Apache Airflow DAG (`amocrm_daily_etl`) orqali jarayonni har kuni avtomatik ishga tushirish.
- **Containerization:** Docker Compose yordamida Airflow, Redis va PostgreSQL muhitini oson ko'tarish.

## Loyiha tuzilmasi
```text
amocrm_etl/
├── dags/
│   └── amocrm_dag.py        # Airflow DAG fayli (amocrm_daily_etl)
├── etl.py                   # Asosiy ETL skripti
├── docker-compose.yaml      # Docker Compose konfiguratsiyasi
├── Dockerfile               # Airflow uchun maxsus Docker image
├── requirements.txt         # Kerakli Python kutubxonalari
├── .env.example             # Muhit o'zgaruvchilari shabloni
└── .gitignore               # Maxfiy fayllarni (.env, venv/) yashirish