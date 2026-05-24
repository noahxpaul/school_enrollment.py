from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    ForeignKey,
    Table
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# -----------------------------
# Database Setup
# -----------------------------
engine = create_engine("sqlite:///school_enrollment.db", echo=True)

Base = declarative_base()

# -----------------------------
# Association Table
# -----------------------------
student_courses = Table(
    "student_courses",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id")),
    Column("course_id", Integer, ForeignKey("courses.id"))
)

# -----------------------------
# Models
# -----------------------------
class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

    teachers = relationship("Teacher", back_populates="department")

    def __repr__(self):
        return f"Department(name='{self.name}')"


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"))

    department = relationship("Department", back_populates="teachers")
    courses = relationship("Course", back_populates="teacher")

    def __repr__(self):
        return f"Teacher(name='{self.name}')"


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"))

    teacher = relationship("Teacher", back_populates="courses")

    students = relationship(
        "Student",
        secondary=student_courses,
        back_populates="courses"
    )

    def __repr__(self):
        return f"Course(title='{self.title}')"


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)

    courses = relationship(
        "Course",
        secondary=student_courses,
        back_populates="students"
    )

    def __repr__(self):
        return f"Student(name='{self.name}')"


# -----------------------------
# Create Tables
# -----------------------------
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

# -----------------------------
# Sample Data
# -----------------------------

# Departments
math_dept = Department(name="Mathematics")
science_dept = Department(name="Science")

session.add_all([math_dept, science_dept])

# Teachers
teacher1 = Teacher(name="Alice Johnson", department=math_dept)
teacher2 = Teacher(name="Bob Smith", department=math_dept)
teacher3 = Teacher(name="Carol Davis", department=science_dept)
teacher4 = Teacher(name="David Wilson", department=science_dept)

session.add_all([teacher1, teacher2, teacher3, teacher4])

# Courses
course1 = Course(title="Algebra", teacher=teacher1)
course2 = Course(title="Calculus", teacher=teacher1)
course3 = Course(title="Geometry", teacher=teacher2)
course4 = Course(title="Biology", teacher=teacher3)
course5 = Course(title="Chemistry", teacher=teacher4)

session.add_all([
    course1,
    course2,
    course3,
    course4,
    course5
])

# Students
student1 = Student(name="Emma Brown", email="emma@example.com")
student2 = Student(name="Liam White", email="liam@example.com")
student3 = Student(name="Olivia Green", email="olivia@example.com")
student4 = Student(name="Noah Black", email="noah@example.com")
student5 = Student(name="Sophia Gray", email="sophia@example.com")
student6 = Student(name="James King", email="james@example.com")

session.add_all([
    student1,
    student2,
    student3,
    student4,
    student5,
    student6
])

# Enrollments
course1.students.extend([
    student1,
    student2,
    student3,
    student4
])

course2.students.extend([
    student1,
    student5,
    student6
])

course3.students.extend([
    student2,
    student3,
    student5
])

course4.students.extend([
    student1,
    student2,
    student3,
    student4,
    student5
])

course5.students.extend([
    student4,
    student5,
    student6
])

session.commit()

# -----------------------------
# Demonstrations
# -----------------------------

print("\n===== Departments and Teachers =====")
for department in session.query(Department).all():
    print(f"\n{department.name}")
    for teacher in department.teachers:
        print(f"  - {teacher.name}")

print("\n===== Teachers and Courses =====")
for teacher in session.query(Teacher).all():
    print(f"\n{teacher.name}")
    for course in teacher.courses:
        print(f"  - {course.title}")

print("\n===== Courses and Enrolled Students =====")
for course in session.query(Course).all():
    print(f"\n{course.title}")
    for student in course.students:
        print(f"  - {student.name}")

print("\n===== Students and Their Courses =====")
for student in session.query(Student).all():
    print(f"\n{student.name}")
    for course in student.courses:
        print(f"  - {course.title}")

print("\n===== Courses With More Than 3 Students =====")
for course in session.query(Course).all():
    if len(course.students) > 3:
        print(
            f"{course.title} has {len(course.students)} enrolled students"
        )

session.close()