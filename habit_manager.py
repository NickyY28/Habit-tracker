import psycopg2
from db_setup import Database

class HabitManager:
    def __init__(self):
        self.db = Database()
    
    def create_habit(self, name, description=""):
        """Create a new habit"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO habits (name, description) VALUES (%s, %s) RETURNING id",
                (name, description)
            )
            habit_id = cursor.fetchone()[0]
            conn.commit()
            print(f"✅ Habit '{name}' created with ID: {habit_id}")
            return habit_id
        except Exception as e:
            conn.rollback()
            print(f"❌ Error creating habit: {e}")
            return None
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def list_habits(self):
        """List all habits"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, description, created_at FROM habits ORDER BY id"
            )
            habits = cursor.fetchall()
            return habits
        except Exception as e:
            print(f"❌ Error listing habits: {e}")
            return []
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def get_habit_by_id(self, habit_id):
        """Get a specific habit by ID"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, description, created_at FROM habits WHERE id = %s",
                (habit_id,)
            )
            habit = cursor.fetchone()
            return habit
        except Exception as e:
            print(f"❌ Error getting habit: {e}")
            return None
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def delete_habit(self, habit_id):
        """Delete a habit"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM habits WHERE id = %s", (habit_id,))
            conn.commit()
            if cursor.rowcount > 0:
                print(f"✅ Habit ID {habit_id} deleted")
                return True
            else:
                print(f"❌ Habit ID {habit_id} not found")
                return False
        except Exception as e:
            conn.rollback()
            print(f"❌ Error deleting habit: {e}")
            return False
        finally:
            cursor.close()
            self.db.return_connection(conn)

# Test the HabitManager
if __name__ == "__main__":
    manager = HabitManager()
    
    # Create a test habit
    manager.create_habit("Drink Water", "Drink 8 glasses of water daily")
    manager.create_habit("Exercise", "30 minutes of exercise")
    
    # List all habits
    print("\n📋 All Habits:")
    habits = manager.list_habits()
    for habit in habits:
        print(f"ID: {habit[0]}, Name: {habit[1]}, Description: {habit[2]}")