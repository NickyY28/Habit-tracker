import psycopg2
from datetime import datetime, date, timedelta
from db_setup import Database

class HabitStats:
    def __init__(self):
        self.db = Database()
    
    def get_weekly_summary(self, habit_id):
        """Get completion stats for the last 7 days"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            today = date.today()
            week_ago = today - timedelta(days=6)  # Last 7 days including today
            
            cursor.execute("""
                SELECT 
                    COUNT(*) FILTER (WHERE completed = TRUE) as completed_days,
                    COUNT(*) as total_logged_days,
                    ROUND(COUNT(*) FILTER (WHERE completed = TRUE) * 100.0 / 7, 2) as completion_rate
                FROM habit_logs
                WHERE habit_id = %s 
                AND log_date BETWEEN %s AND %s
            """, (habit_id, week_ago, today))
            
            result = cursor.fetchone()
            return {
                'completed_days': result[0],
                'total_logged_days': result[1],
                'completion_rate': result[2],
                'start_date': week_ago,
                'end_date': today
            }
        except Exception as e:
            print(f"❌ Error getting weekly summary: {e}")
            return None
        finally:
            cursor.close()
            self.db.return_connection(conn)
    
    def get_current_streak(self, habit_id):
        """Get current streak (consecutive days from today backwards)"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                WITH RECURSIVE date_series AS (
                SELECT CURRENT_DATE::date as check_date
                UNION ALL
                SELECT (check_date - INTERVAL '1 day')::date
                FROM date_series
                WHERE check_date > CURRENT_DATE - INTERVAL '365 days'
            )
            SELECT COUNT(*) as streak
            FROM date_series ds
            WHERE EXISTS (
                SELECT 1 FROM habit_logs hl
                WHERE hl.habit_id = %s 
                AND hl.log_date = ds.check_date
                AND hl.completed = TRUE
            )
            AND NOT EXISTS (
                SELECT 1 FROM date_series ds2
                WHERE ds2.check_date > ds.check_date
                AND ds2.check_date <= CURRENT_DATE
                AND NOT EXISTS (
                    SELECT 1 FROM habit_logs hl2
                    WHERE hl2.habit_id = %s
                    AND hl2.log_date = ds2.check_date
                    AND hl2.completed = TRUE
                    )
                )
            """, (habit_id, habit_id))
        
            streak = cursor.fetchone()[0]
            return streak
        except Exception as e:
            print(f"❌ Error getting current streak: {e}")
            return 0
        finally:
            cursor.close()
            self.db.return_connection(conn)

    def get_longest_streak(self, habit_id):
        """Get longest streak ever using window functions"""
        conn = self.db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                WITH completed_dates AS (
                    SELECT log_date
                    FROM habit_logs
                    WHERE habit_id = %s AND completed = TRUE
                    ORDER BY log_date
                ),
                streak_groups AS (
                    SELECT 
                        log_date,
                        log_date - (ROW_NUMBER() OVER (ORDER BY log_date))::int AS streak_group
                    FROM completed_dates
                ),
                streaks AS (
                    SELECT 
                        streak_group,
                        COUNT(*) as streak_length,
                        MIN(log_date) as streak_start,
                        MAX(log_date) as streak_end
                    FROM streak_groups
                    GROUP BY streak_group
                )
                SELECT 
                    streak_length,
                    streak_start,
                    streak_end
                FROM streaks
                ORDER BY streak_length DESC
                LIMIT 1
            """, (habit_id,))
            
            result = cursor.fetchone()
            if result:
                return {
                    'length': result[0],
                    'start_date': result[1],
                    'end_date': result[2]
                }
            return {'length': 0, 'start_date': None, 'end_date': None}
        except Exception as e:
            print(f"❌ Error getting longest streak: {e}")
            return {'length': 0, 'start_date': None, 'end_date': None}
        finally:
            cursor.close()
            self.db.return_connection(conn)

# Test stats
if __name__ == "__main__":
    stats = HabitStats()
    
    habit_id = 1
    
    # Weekly summary
    print(f"\n📊 Weekly Summary for Habit ID {habit_id}:")
    weekly = stats.get_weekly_summary(habit_id)
    if weekly:
        print(f"Completed: {weekly['completed_days']}/7 days")
        print(f"Completion Rate: {weekly['completion_rate']}%")
    
    # Current streak
    print(f"\n🔥 Current Streak:")
    current = stats.get_current_streak(habit_id)
    print(f"{current} days")
    
    # Longest streak
    print(f"\n🏆 Longest Streak:")
    longest = stats.get_longest_streak(habit_id)
    print(f"{longest['length']} days ({longest['start_date']} to {longest['end_date']})")