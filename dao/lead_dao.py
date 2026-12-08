from psycopg.rows import dict_row


def list_membership_plans(db):
    with db.cursor(row_factory=dict_row) as cursor:
        cursor.execute(
            "SELECT id, plan_name, price, duration, description FROM membership_plans WHERE is_active = TRUE ORDER BY price"
        )
        return cursor.fetchall()


def create_lead(db, lead):
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO leads (full_name, phone, email, fitness_goal, membership_plan, source, utm_data)
                VALUES (%(full_name)s, %(phone)s, %(email)s, %(fitness_goal)s, %(membership_plan)s, %(source)s, %(utm_data)s)
                """,
                lead,
            )
        db.commit()
    except Exception:
        db.rollback()
        raise
