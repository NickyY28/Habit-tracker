from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import date, datetime, timedelta
from habit_manager import HabitManager
from logger import HabitLogger
from stats import HabitStats
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')
# Initialize database managers
manager = HabitManager()
logger = HabitLogger()
stats = HabitStats()

@app.route('/')
def index():
    """Home page - show all habits and today's logs"""
    habits = manager.list_habits()
    today_logs = logger.get_all_logs_today()
    
    # Get quick stats for each habit
    habit_stats = []
    for habit in habits:
        current_streak = stats.get_current_streak(habit[0])
        weekly = stats.get_weekly_summary(habit[0])
        habit_stats.append({
            'id': habit[0],
            'name': habit[1],
            'description': habit[2],
            'current_streak': current_streak,
            'weekly_rate': weekly['completion_rate'] if weekly else 0
        })
    
    return render_template('index.html', habits=habit_stats, today_logs=today_logs)

@app.route('/create', methods=['GET', 'POST'])
def create_habit():
    """Create a new habit"""
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description', '')
        
        if name:
            habit_id = manager.create_habit(name, description)
            if habit_id:
                flash(f'✅ Habit "{name}" created successfully!', 'success')
                return redirect(url_for('index'))
            else:
                flash('❌ Error creating habit', 'error')
        else:
            flash('❌ Habit name is required', 'error')
    
    return render_template('create_habit.html')

@app.route('/log/<int:habit_id>', methods=['GET', 'POST'])
def log_habit_page(habit_id):
    """Log a habit"""
    habit = manager.get_habit_by_id(habit_id)
    
    if not habit:
        flash('❌ Habit not found', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        log_date_str = request.form.get('log_date')
        completed = request.form.get('completed') == 'on'
        notes = request.form.get('notes', '')
        
        try:
            log_date = datetime.strptime(log_date_str, '%Y-%m-%d').date()
            logger.log_habit(habit_id, log_date, completed, notes)
            flash(f'✅ Logged "{habit[1]}" for {log_date}', 'success')
            return redirect(url_for('index'))
        except ValueError:
            flash('❌ Invalid date format', 'error')
    
    return render_template('log_habit.html', habit=habit, today=date.today())

@app.route('/stats/<int:habit_id>')
def view_stats(habit_id):
    """View statistics for a habit"""
    habit = manager.get_habit_by_id(habit_id)
    
    if not habit:
        flash('❌ Habit not found', 'error')
        return redirect(url_for('index'))
    
    # Get statistics
    weekly = stats.get_weekly_summary(habit_id)
    current_streak = stats.get_current_streak(habit_id)
    longest = stats.get_longest_streak(habit_id)
    
    # Get recent logs (last 30 days)
    end_date = date.today()
    start_date = end_date - timedelta(days=29)
    recent_logs = logger.get_logs_by_habit(habit_id, start_date, end_date)
    
    return render_template('stats.html', 
                         habit=habit,
                         weekly=weekly,
                         current_streak=current_streak,
                         longest=longest,
                         recent_logs=recent_logs)

@app.route('/delete/<int:habit_id>', methods=['POST'])
def delete_habit(habit_id):
    """Delete a habit"""
    habit = manager.get_habit_by_id(habit_id)
    
    if habit:
        if manager.delete_habit(habit_id):
            flash(f'✅ Habit "{habit[1]}" deleted', 'success')
        else:
            flash('❌ Error deleting habit', 'error')
    else:
        flash('❌ Habit not found', 'error')
    
    return redirect(url_for('index'))

@app.route('/quick-log/<int:habit_id>', methods=['POST'])
def quick_log(habit_id):
    """Quick log for today (AJAX endpoint)"""
    try:
        logger.log_habit(habit_id, date.today(), True, "")
        return jsonify({'success': True, 'message': 'Logged successfully!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)