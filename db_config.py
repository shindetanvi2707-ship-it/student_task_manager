import mysql.connector

#Database connection Details
def get_database_connection():

    connection = mysql.connector.connect(

        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user = "3ueZTxWdmn7CAD9.root",
        password = "SqRrx2zkLnyoeECQ",
        database = "student_task_manager",
        port = "4000"
    )

    return connection