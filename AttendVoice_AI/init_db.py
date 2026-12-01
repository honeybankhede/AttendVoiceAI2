
from app import app, db
import models

with app.app_context():
    db.create_all()

    print("\nAttendVoice AI database initialized!")

    print("\nCreated database tables:")

    for table_name in sorted(db.metadata.tables.keys()):
        print(" -", table_name)

    print("\nDatabase setup completed successfully.")
