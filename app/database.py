from sqlmodel import create_engine, Session

DATABASE_URL = "mysql+mysqlconnector://root:password@database:3306/appdb"
engine = create_engine(DATABASE_URL)

def get_session():
    with Session(engine) as session:
        yield session