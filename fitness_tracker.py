import sqlite3
from datetime import datetime

class FitnessTracker:
    def __init__(self):
        """Initialize the database connection and create tables if they don't exist"""
        self.conn = sqlite3.connect('fitness_tracker.db')
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exercise_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                muscle_group TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exercises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER,
                sets INTEGER,
                reps INTEGER,
                weight REAL,
                FOREIGN KEY (category_id) REFERENCES exercise_categories(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS workout_routines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                date_created TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS routine_exercises (
                routine_id INTEGER,
                exercise_id INTEGER,
                FOREIGN KEY (routine_id) REFERENCES workout_routines(id),
                FOREIGN KEY (exercise_id) REFERENCES exercises(id),
                PRIMARY KEY (routine_id, exercise_id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS fitness_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                target_date TEXT,
                target_value REAL,
                current_value REAL DEFAULT 0,
                category TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()

    def close_connection(self):
        """Close the database connection"""
        self.conn.close()

    def add_exercise_category(self):
        """Add a new exercise category to the database"""
        print("\n--- Add Exercise Category ---")
        name = input("Enter category name: ")
        muscle_group = input("Enter muscle group (optional): ")
        
        self.cursor.execute(
            "INSERT INTO exercise_categories (name, muscle_group) VALUES (?, ?)",
            (name, muscle_group if muscle_group else None)
        )
        self.conn.commit()
        print(f"Category '{name}' added successfully!")

    def view_exercises_by_category(self):
        """View exercises grouped by category"""
        print("\n--- Exercises by Category ---")
        self.cursor.execute('''
            SELECT ec.name, GROUP_CONCAT(e.name, ', ') 
            FROM exercise_categories ec
            LEFT JOIN exercises e ON ec.id = e.category_id
            GROUP BY ec.id
        ''')
        
        categories = self.cursor.fetchall()
        if not categories:
            print("No categories found.")
            return
            
        for category, exercises in categories:
            print(f"\n{category}:")
            print(exercises if exercises else "No exercises in this category")

    def delete_exercise_category(self):
        """Delete an exercise category and its associated exercises"""
        print("\n--- Delete Exercise Category ---")
        self.view_exercise_categories()
        
        try:
            category_id = int(input("\nEnter category ID to delete: "))
            
            # First delete associated exercises
            self.cursor.execute("DELETE FROM exercises WHERE category_id = ?", (category_id,))
            
            # Then delete the category
            self.cursor.execute("DELETE FROM exercise_categories WHERE id = ?", (category_id,))
            self.conn.commit()
            
            print("Category deleted successfully!")
        except ValueError:
            print("Please enter a valid number.")

    def create_workout_routine(self):
        """Create a custom workout routine by selecting exercises"""
        print("\n--- Create Workout Routine ---")
        routine_name = input("Enter routine name: ")
        
        # Create the routine
        self.cursor.execute(
            "INSERT INTO workout_routines (name) VALUES (?)",
            (routine_name,)
        )
        routine_id = self.cursor.lastrowid
        
        # Add exercises to routine
        while True:
            print("\nAvailable Exercises:")
            self.cursor.execute("SELECT id, name FROM exercises")
            exercises = self.cursor.fetchall()
            
            if not exercises:
                print("No exercises available. Please add some first.")
                break
                
            for ex_id, name in exercises:
                print(f"{ex_id}. {name}")
                
            print("\n0. Finish adding exercises")
            try:
                exercise_id = int(input("Select exercise to add (by ID): "))
                if exercise_id == 0:
                    break
                    
                # Add exercise to routine
                self.cursor.execute(
                    "INSERT INTO routine_exercises VALUES (?, ?)",
                    (routine_id, exercise_id)
                )
                self.conn.commit()
                print("Exercise added to routine!")
            except ValueError:
                print("Please enter a valid number.")
        
        print(f"\nRoutine '{routine_name}' created successfully!")

    def view_workout_routines(self):
        """View all workout routines with their exercises"""
        print("\n--- Workout Routines ---")
        self.cursor.execute("SELECT id, name, date_created FROM workout_routines")
        routines = self.cursor.fetchall()
        
        if not routines:
            print("No routines found.")
            return
            
        for routine_id, name, date_created in routines:
            print(f"\nRoutine: {name} (Created: {date_created})")
            print("Exercises:")
            
            self.cursor.execute('''
                SELECT e.name 
                FROM exercises e
                JOIN routine_exercises re ON e.id = re.exercise_id
                WHERE re.routine_id = ?
            ''', (routine_id,))
            
            exercises = self.cursor.fetchall()
            for exercise in exercises:
                print(f"- {exercise[0]}")

    def set_fitness_goals(self):
        """Set new fitness goals for the user"""
        print("\n--- Set Fitness Goals ---")
        description = input("Enter goal description: ")
        target_date = input("Enter target date (YYYY-MM-DD): ")
        target_value = float(input("Enter target value: "))
        category = input("Enter goal category: ")
        
        self.cursor.execute('''
            INSERT INTO fitness_goals 
            (description, target_date, target_value, category)
            VALUES (?, ?, ?, ?)
        ''', (description, target_date, target_value, category))
        
        self.conn.commit()
        print("Fitness goal set successfully!")

    def view_progress_towards_goals(self):
        """View progress towards all fitness goals"""
        print("\n--- Fitness Goal Progress ---")
        self.cursor.execute('''
            SELECT description, target_value, current_value, 
                   (current_value/target_value)*100 as progress_percent
            FROM fitness_goals
        ''')
        
        goals = self.cursor.fetchall()
        if not goals:
            print("No fitness goals set.")
            return
            
        for desc, target, current, progress in goals:
            print(f"\nGoal: {desc}")
            print(f"Progress: {current}/{target} ({progress:.1f}%)")
            print("=" * 20)

    def main_menu(self):
        """Display the main menu and handle user input"""
        while True:
            print("\n=== Fitness Tracker ===")
            print("1. Add exercise category")
            print("2. View exercises by category")
            print("3. Delete exercise category")
            print("4. Create Workout Routine")
            print("5. View Workout Routines")
            print("6. View Exercise Progress")
            print("7. Set Fitness Goals")
            print("8. View Progress towards Fitness Goals")
            print("9. Quit")
            
            choice = input("\nEnter your choice (1-9): ")
            
            if choice == "1":
                self.add_exercise_category()
            elif choice == "2":
                self.view_exercises_by_category()
            elif choice == "3":
                self.delete_exercise_category()
            elif choice == "4":
                self.create_workout_routine()
            elif choice == "5":
                self.view_workout_routines()
            elif choice == "6":
                self.view_exercise_progress()
            elif choice == "7":
                self.set_fitness_goals()
            elif choice == "8":
                self.view_progress_towards_goals()
            elif choice == "9":
                print("Goodbye!")
                self.close_connection()
                break
            else:
                print("Invalid choice. Please enter a number between 1-9.")

if __name__ == "__main__":
    tracker = FitnessTracker()
    tracker.main_menu()