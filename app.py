from flask import Flask, request, render_template,redirect,session

from db_config import get_database_connection

# Create Flask Application
app = Flask(__name__)

app.secret_key = 'student_task_manager'

#login page
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        #create database connection
        connection = get_database_connection()

        #create cursor object
        cursor = connection.cursor(dictionary=True)

        #query
        query ="""
            SELECT * FROM users
            WHERE username = %s AND password = %s
        """
        cursor.execute(query,(username, password))

        user = cursor.fetchone()

        cursor.close()

        connection.close()

        #check if user if authentication
        if user:
            session ['user_id']= user ['user_id']
            session ['full_name']= user ['full_name']

            # if user present in session redirect to dashboard
            return redirect('/')
        else:

            return render_template(
                'login.html',
                error='Invalid user or password'
            )

    return render_template(
        'login.html',
        error=None
    )

# logout
@app.route('/logout')
def logout():
    session.clear()

    return redirect('/login')



#Dashboard (Home page)
@app.route('/')
def home():

    #check user login
    if 'user_id' not in session:

        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #creat cursor object
    cursor = connection.cursor()

    #---------------------------------
    #Total Students
    #---------------------------------

    cursor.execute("SELECT COUNT(*) FROM students")

    total_student = cursor.fetchone()[0]

    #---------------------------------
    #Total Tasks
    #---------------------------------

    cursor.execute("SELECT COUNT(*) FROM tasks")

    total_tasks = cursor.fetchone()[0]

    #---------------------------------
    #Total attendance record
    #---------------------------------
    cursor.execute("SELECT COUNT(*) FROM attendance")

    total_attendance = cursor.fetchone()[0]

    #---------------------------------
    #Total assignment
    #---------------------------------

    cursor.execute("SELECT COUNT(*) FROM student_tasks")
    
    total_assignment = cursor.fetchone()[0]

    #close connection
    cursor.close()
    connection.close()

    #load dashboard page
    return render_template(
        'index.html',
        total_student=total_student,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignment=total_assignment
    )    


# Add Student page
@app.route('/add_student/', methods=['GET','POST'])
def add_student():

#check user login
    if 'user_id' not in session:
    
            return redirect('/login')

    #Create datbase connection
    connection = get_database_connection()

    # Create cursor objevt
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        #Get form data

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        #SQL insert query to add student
        query ="""
            INSERT INTO students

            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            )
            VALUES
            (%s, %s, %s, %s, %s, %s, CURDATE())
        """
        # Execute query (Run)

        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name
            )
        )

        # Save chenges
        connection.commit()

        # close connection
        cursor.close()

        connection.close()

        # Radirect to students list page
        return redirect('/students')

    # Load page
    return render_template('add_student.html')

# student list page
@app.route('/students')
def students():

#check user login
    if 'user_id' not in session:

        return redirect('/login')
    
    #creat database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    # sql queryto fetch all student
    query = """
        SELECT * FROM students
        ORDER BY student_id DESC
    """
    # execute query
    cursor.execute(query)


    # fetch all students
    student_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    # send data to HTML page 
    return render_template(
        'students.html',
        students=student_list
    )

#Edit student page
@app.route('/edit_student/<int:student_id>', methods=['GET','POST'])
def edit_student(student_id):

#check user login
    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    #creat cursor object
    cursor = connection.cursor(dictionary=True)
 
    #check form submission
    if request.method == 'POST':

        #get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']
         

        # SQL update query
        query = """
            UPDATE students 
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s
        """

        #execute query
        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                student_id
            )
        )

        # save changes
    connection.commit()        

        # close connection
    cursor.close()
    connection.close()

        # redirect to student list
    return redirect('/students')

    #fetch existing student data
    query = """
        SELECT * from students
        WHERE student_id = %s
    """

    cursor.execute(query,(student_id,))

    # fetch single student
    student = cursor.fetchone()

    #close connection
    cursor.close()
    connection.close()


    return render_template(
        'edit_student.html',
        student=student
    )

#Delet student route
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):

#check user login
    if 'user_id' not in session:

        return redirect('/login')

    # create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL dalet query
    query = """
        DELETE FROM students
        WHERE student_id = %s
    """

    cursor.execute(query,(student_id,))

    # save changes
    connection.commit()

    cursor.close()
    connection.close()

    return redirect('/students')

# attendance page
@app.route('/attendance', methods=['GET','POST'])
def attendance():

#check user login
    if 'user_id' not in session:

        return redirect('/login')

        #create database connection
        connection=get_database_connection()

        #create cursor object
        cursor=connection.cursor(dictionary=True)

        #save attendance details
        if request.method == 'POST':

            #get form data
            student_id = request.form['student_id']
            attendance_date = request.form['attendance_date']
            attendance_status = request.form['attendance_status']
            remarks = request.form['remarks']

            # SQL insert query
            query = """
                INSERT INTO attendance
                (
                    student_id,
                    attendance_date,
                    attendance_status,
                    remarks
                )
                VALUES
                (%s, %s, %s, %s)

            """

            #Execute query
            cursor.execute(
                query,
                (
                    student_id,
                    attendance_date,
                    attendance_status,
                    remarks
                )
            )

            # save changes
            connection.commit()

            #close connection
            cursor.close()
            connection.close()

            #redirect to attendance page
            return redirect('/attendance')

        
        #fetch all students
        query = """
            SELECT * FROM students
            ORDER BY first_name ASC;

        """
        cursor.execute(query)

        #fetch students
        student_list = cursor.fetchall()

        #close connection
        cursor.close()
        connection.close()

        #load page
        return render_template(
            'attendance.html',
            students=student_list
        )

# attendance report page
@app.route('/attendance_report')
def attendance_report():

    #check user login
    if 'user_id' not in session:

        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query with inner join
    query="""
        SELECT 

            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,

            students.first_name,
            students.last_name,
            students.course_name
        
        FROM attendance

        INNER JOIN students
            ON attendance.student_id = students.student_id

        ORDER BY attendance.attendance_id DESC

    """
    # rub query
    cursor.execute(query)

    #fetch attendance recors
    attendance_list = cursor.fetchall()

    #CLOSE CONNECTION
    cursor.close()
    connection.close()

    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
 )

#add task page
@app.route('/add_task', methods=['GET','POST'])
def add_task():

    #check user login
    if 'user_id' not in session:

        return redirect('/login')

    #save task
    if request.method == 'POST':

        #Get form data
        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']

        #create database connection
        connection = get_database_connection()

        #create cursor object
        cursor = connection.cursor()

        #SQL insert query
        query = """
            INSERT INTO tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
            VALUES
            (%s, %s, %s, %s)
        """
        #execute query
        cursor.execute(
            query,
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
        )

        #save changes
        connection.commit()

        #close connection
        cursor.close()
        connection.close()

        return redirect('/tasks')
    return render_template(
        'add_task.html'
    )

#task list page
@app.route('/tasks')
def tasks():

    #check user login
    if 'user_id' not in session:

        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #creat cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query to retrieve all tasks
    query = """
        SELECT * FROM tasks
        ORDER BY task_id DESC
    """
    cursor.execute(query)

    #Fetch tasks list
    task_list = cursor.fetchall()

    #close connection
    cursor.close()
    connection.close()

    #load page
    return render_template(
        'tasks.html',
        tasks=task_list
    )

# Assign task to student
@app.route('/assign_task', methods=['GET','POST'])
def assign_task():

    #check user login
    if 'user_id' not in session:

        return redirect('/login')
    
    #create database connection
    connection = get_database_connection()

    # cursor object
    cursor = connection.cursor(dictionary=True)

    # save assingnment
    if request.method == 'POST':

        #get form data
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']

        # SQL insert query
        query ="""
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date
            )
            VALUES
            (%s, %s, %s, %s, %s, CURDATE())

        """
        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
            )
        )

        #save changes
        connection.commit()

        #Redirect page to the student task reports page
        return redirect('/student_tasks')

    # fetch students list
    cursor.execute("""
        SELECT * FROM students
        ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()

    #fetch task list
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #load page
    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )

#student task report page
@app.route('/student_tasks/')
def student_tasks():


    #check user login
    if 'user_id' not in session:

        return redirect('/login')
    
    #create database connection
    connection = get_database_connection()

    #cursor object 
    cursor =connection.cursor(dictionary=True)

    #SQL query with multiple jois
    query ="""
        SELECT

            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,

            students.first_name,
            students.last_name,

            tasks.task_name,
            tasks.maximum_marks

        FROM student_tasks

        INNER JOIN students
            ON student_tasks.student_id = students.student_id

        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id

        ORDER BY student_tasks.student_task_id DESC

    """    

    cursor.execute(query)

    #fetch records
    task_records = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #load page
    return render_template(
        'student_tasks.html',
        task_records=task_records
    )
    


# attendance summary report
@app.route('/attendance_summary')
def attendance_summary():

    #check user login
    if 'user_id' not in session:

        return redirect('/login')

    # create database connection
    Connection = get_database_connection()

    # create cursor object
    cursor = Connection.cursor(dictionary=True)

    #SQL query with condition statement and aggregate function
    query ="""
        SELECT
            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(
                CASE
                    WHEN attendance_status = 'Present'
                    THEN 1
                    ELSE 0
                END
            ) AS total_present,

            SUM(
                CASE
                    WHEN attendance_status ='Absent'
                    THEN 1
                    ELSE 0
                END
            )AS total_absent,

            SUM(
                CASE
                    WHEN attendance_status = 'Leave'
                    THEN 1 
                    ELSE 0
                END
            ) AS total_leave
        
        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC
    """

    #run query
    cursor.execute(query)

    # fetch attendance summary record
    attendance_summary_records = cursor.fetchall()

    #close
    cursor.close()
    Connection.close()

    return render_template(
        'attendance_summary.html',
    attendance_summary_records = attendance_summary_records
    )

# perforemance report page
@app.route('/performance_report')
def performance_report():

    #check user login
    if 'user_id' not in session:

        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query
    query ="""
        SELECT

            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(
                CASE
                    WHEN student_tasks.submission_status = 'Submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks

        FROM students

        LEFT JOIN student_tasks
            ON students.student_id = student_tasks.student_id
        
        GROUP BY
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name

        ORDER BY total_marks DESC
    """

    # fetch report data
    cursor.execute(query)
    performance_records = cursor.fetchall()

    print(performance_records)

    #connection close
    cursor.close()
    connection.close()

    #load report page
    return render_template(
        'performance_report.html',
        performance_record = performance_records
    )




if __name__ == '__main__':


    # Run the Flask application
    app.run(debug=True)