# Intentionally coupled example for comparison; not used by the web app.
import sqlite3
class EnrollmentManager:
    def register(self,name,course,success):
        if success:
            with sqlite3.connect('before.db') as db:
                db.execute('CREATE TABLE IF NOT EXISTS enrollment(name TEXT,course TEXT)')
                db.execute('INSERT INTO enrollment VALUES (?,?)',(name,course))
            print('Payment successful; notification sent (mock)')
        else:
            print('Payment failed')
