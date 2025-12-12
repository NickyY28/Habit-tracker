import psycopg2
from datetime import datetime, date
from db_setup import Database

class HabitLogger:
    def __init__(self):
        self.db = Database()
    
    def log_habit(self, habit_id, log_date=None, completed=True, notes=""):
        """Log a habit for a specific date"""
        if log_date is None:
            log_date = date.today()
        
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            # Use INSERT ... ON CONFLICT to handle duplicates
            cursor.execute("""
                INSERT INTO habit_logs (habit_id, log_date, completed, notes)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (habit_id, log_date) 
                DO UPDATE SET completed = %s, notes = %s
                RETURNING id
            """, (habit_id, log_date, completed, notes, completed, notes))
            
            log_id = cursor.fetchone()[0]
            conn.commit()
            status = "✅ Completed" if completed else "❌ Not completed"
            print(f"{status} - Habit ID {habit_id} logged for {log_date}")
            return log_id
        except Exception as e:
            conn.rollback()
            print(f"❌ Error logging habit: {e}")
            return None
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def get_logs_by_habit(self, habit_id, start_date=None, end_date=None):
        """Get logs for a specific habit within a date range"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            
            if start_date and end_date:
                cursor.execute("""
                    SELECT id, habit_id, log_date, completed, notes
                    FROM habit_logs
                    WHERE habit_id = %s AND log_date BETWEEN %s AND %s
                    ORDER BY log_date DESC
                """, (habit_id, start_date, end_date))
            else:
                cursor.execute("""
                    SELECT id, habit_id, log_date, completed, notes
                    FROM habit_logs
                    WHERE habit_id = %s
                    ORDER BY log_date DESC
                """, (habit_id,))
            
            logs = cursor.fetchall()
            return logs
        except Exception as e:
            print(f"❌ Error getting logs: {e}")
            return []
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def get_all_logs_today(self):
        """Get all logs for today"""
        today = date.today()
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT hl.id, h.name, hl.completed, hl.notes
                FROM habit_logs hl
                JOIN habits h ON hl.habit_id = h.id
                WHERE hl.log_date = %s
                ORDER BY h.name
            """, (today,))
            logs = cursor.fetchall()
            return logs
        except Exception as e:
            print(f"❌ Error getting today's logs: {e}")
            return []
        finally:
            cursor.close()
            self.db.return_connection(conn)

# Test the logger
if __name__ == "__main__":
    from datetime import timedelta
    
    logger = HabitLogger()
    
    # Log habit ID 1 for today
    logger.log_habit(1, completed=True, notes="Felt great!")
    
    # Log for yesterday
    yesterday = date.today() - timedelta(days=1)
    logger.log_habit(1, log_date=yesterday, completed=True)
    
    # Get all logs for habit 1
    print("\n📝 Logs for Habit ID 1:")
    logs = logger.get_logs_by_habit(1)
    for log in logs:
        print(f"Date: {log[2]}, Completed: {log[3]}, Notes: {log[4]}")