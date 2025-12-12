from habit_manager import HabitManager
from logger import HabitLogger
from stats import HabitStats
from datetime import date, datetime, timedelta

def clear_screen():
    """Clear the console screen"""
    import os
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*50)
    print(f"  {title}")
    print("="*50 + "\n")

def display_habits(manager):
    """Display all habits"""
    habits = manager.list_habits()
    if not habits:
        print("📭 No habits found. Create one first!")
        return False
    
    print("\n📋 Your Habits:")
    for habit in habits:
        print(f"  [{habit[0]}] {habit[1]}")
        if habit[2]:
            print(f"      ↳ {habit[2]}")
    print()
    return True

def create_habit_menu(manager):
    """Menu to create a new habit"""
    print_header("Create New Habit")
    name = input("Habit name: ").strip()
    if not name:
        print("❌ Habit name cannot be empty!")
        return
    
    description = input("Description (optional): ").strip()
    manager.create_habit(name, description)
    input("\nPress Enter to continue...")

def log_habit_menu(manager, logger):
    """Menu to log a habit"""
    print_header("Log Habit")
    
    if not display_habits(manager):
        input("\nPress Enter to continue...")
        return
    
    try:
        habit_id = int(input("Enter habit ID to log: "))
        habit = manager.get_habit_by_id(habit_id)
        
        if not habit:
            print(f"❌ Habit ID {habit_id} not found!")
            input("\nPress Enter to continue...")
            return
        
        print(f"\nLogging: {habit[1]}")
        print("1. Log for today")
        print("2. Log for a past date")
        choice = input("Choose option (1-2): ").strip()
        
        log_date = None
        if choice == "2":
            date_str = input("Enter date (YYYY-MM-DD): ").strip()
            try:
                log_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                print("❌ Invalid date format!")
                input("\nPress Enter to continue...")
                return
        
        completed = input("Completed? (y/n, default=y): ").strip().lower() != 'n'
        notes = input("Notes (optional): ").strip()
        
        logger.log_habit(habit_id, log_date, completed, notes)
        input("\nPress Enter to continue...")
        
    except ValueError:
        print("❌ Invalid input!")
        input("\nPress Enter to continue...")

def view_stats_menu(manager, stats):
    """Menu to view habit statistics"""
    print_header("Habit Statistics")
    
    if not display_habits(manager):
        input("\nPress Enter to continue...")
        return
    
    try:
        habit_id = int(input("Enter habit ID to view stats: "))
        habit = manager.get_habit_by_id(habit_id)
        
        if not habit:
            print(f"❌ Habit ID {habit_id} not found!")
            input("\nPress Enter to continue...")
            return
        
        print(f"\n📊 Statistics for: {habit[1]}")
        print("-" * 50)
        
        # Weekly summary
        weekly = stats.get_weekly_summary(habit_id)
        if weekly:
            print(f"\n📅 Last 7 Days:")
            print(f"  Completed: {weekly['completed_days']}/7 days")
            print(f"  Completion Rate: {weekly['completion_rate']}%")
        
        # Current streak
        current_streak = stats.get_current_streak(habit_id)
        print(f"\n🔥 Current Streak: {current_streak} days")
        
        # Longest streak
        longest = stats.get_longest_streak(habit_id)
        if longest['length'] > 0:
            print(f"\n🏆 Longest Streak: {longest['length']} days")
            print(f"  From {longest['start_date']} to {longest['end_date']}")
        else:
            print(f"\n🏆 Longest Streak: 0 days")
        
        input("\n\nPress Enter to continue...")
        
    except ValueError:
        print("❌ Invalid input!")
        input("\nPress Enter to continue...")

def delete_habit_menu(manager):
    """Menu to delete a habit"""
    print_header("Delete Habit")
    
    if not display_habits(manager):
        input("\nPress Enter to continue...")
        return
    
    try:
        habit_id = int(input("Enter habit ID to delete: "))
        habit = manager.get_habit_by_id(habit_id)
        
        if not habit:
            print(f"❌ Habit ID {habit_id} not found!")
            input("\nPress Enter to continue...")
            return
        
        confirm = input(f"⚠️  Delete '{habit[1]}'? This will also delete all logs! (y/n): ")
        if confirm.lower() == 'y':
            manager.delete_habit(habit_id)
        else:
            print("❌ Deletion cancelled")
        
        input("\nPress Enter to continue...")
        
    except ValueError:
        print("❌ Invalid input!")
        input("\nPress Enter to continue...")

def main():
    """Main application loop"""
    manager = HabitManager()
    logger = HabitLogger()
    stats = HabitStats()
    
    while True:
        clear_screen()
        print_header("🎯 HABIT TRACKER")
        
        print("1. Create new habit")
        print("2. Log habit")
        print("3. View statistics")
        print("4. List all habits")
        print("5. Delete habit")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            create_habit_menu(manager)
        elif choice == "2":
            log_habit_menu(manager, logger)
        elif choice == "3":
            view_stats_menu(manager, stats)
        elif choice == "4":
            print_header("All Habits")
            display_habits(manager)
            input("\nPress Enter to continue...")
        elif choice == "5":
            delete_habit_menu(manager)
        elif choice == "6":
            print("\n👋 Goodbye! Keep building those habits!")
            break
        else:
            print("❌ Invalid choice! Please try again.")
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()