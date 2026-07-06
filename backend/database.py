"""Database abstraction layer - MySQL implementation."""
import json
import mysql.connector
from mysql.connector import Error
from datetime import datetime
from typing import Optional, Dict, List
from backend.models import ApplicationStatusResponse, ProcessingStatus, LoanDecisionResponse
from backend.config import config


class Database:
    """MySQL-based database for applications and decisions."""

    def __init__(self):
        """Initialize database connection."""
        self.host = "localhost"
        self.user = "root"
        self.password = "Tek@12345"
        self.database = "loan_approval_system"
        self.connection = None
        self._connect()

    def _connect(self):
        """Establish database connection."""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            print(f"✅ Connected to MySQL database: {self.database}")
        except Error as e:
            print(f"❌ Database connection error: {e}")
            raise

    def _execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """Execute SELECT query and return results."""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            results = cursor.fetchall()
            cursor.close()
            return results
        except Error as e:
            print(f"❌ Query error: {e}")
            return []

    def _execute_update(self, query: str, params: tuple = None) -> bool:
        """Execute INSERT/UPDATE query."""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            self.connection.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"❌ Update error: {e}")
            self.connection.rollback()
            return False

    def save_application(self, app_id: str, application_data: dict) -> None:
        """Save application data to database."""
        try:
            query = """
            INSERT INTO applications
            (application_id, age, income, employment_type, credit_score,
             loan_amount, tenure_months, existing_liabilities, location)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            updated_at = CURRENT_TIMESTAMP
            """
            params = (
                app_id,
                application_data.get('age'),
                application_data.get('income'),
                application_data.get('employment_type'),
                application_data.get('credit_score'),
                application_data.get('loan_amount'),
                application_data.get('tenure_months'),
                application_data.get('existing_liabilities', 0),
                application_data.get('location', 'Unknown')
            )
            self._execute_update(query, params)
        except Exception as e:
            print(f"❌ Error saving application: {e}")

    def get_application(self, app_id: str) -> Optional[dict]:
        """Get application data by ID."""
        try:
            query = "SELECT * FROM applications WHERE application_id = %s"
            results = self._execute_query(query, (app_id,))
            return results[0] if results else None
        except Exception as e:
            print(f"❌ Error retrieving application: {e}")
            return None

    def get_all_applications(self) -> Dict[str, dict]:
        """Get all applications."""
        try:
            query = "SELECT * FROM applications ORDER BY submission_time DESC"
            results = self._execute_query(query)
            return {app['application_id']: dict(app) for app in results}
        except Exception as e:
            print(f"❌ Error retrieving applications: {e}")
            return {}

    def save_state(self, app_id: str, state_data: dict) -> None:
        """Save application processing state."""
        try:
            query = """
            INSERT INTO application_states
            (application_id, submission_time)
            VALUES (%s, NOW())
            ON DUPLICATE KEY UPDATE
            last_updated = CURRENT_TIMESTAMP
            """
            params = (app_id,)
            self._execute_update(query, params)
        except Exception as e:
            print(f"❌ Error saving state: {e}")

    def get_state(self, app_id: str) -> Optional[dict]:
        """Get application processing state."""
        try:
            query = "SELECT * FROM application_states WHERE application_id = %s"
            results = self._execute_query(query, (app_id,))
            if results:
                state = dict(results[0])
                # Parse JSON fields
                if state.get('profile_analysis'):
                    state['profile_analysis'] = json.loads(state['profile_analysis'])
                if state.get('risk_analysis'):
                    state['risk_analysis'] = json.loads(state['risk_analysis'])
                if state.get('decision_result'):
                    state['decision_result'] = json.loads(state['decision_result'])
                if state.get('compliance_result'):
                    state['compliance_result'] = json.loads(state['compliance_result'])
                return state
            return None
        except Exception as e:
            print(f"❌ Error retrieving state: {e}")
            return None

    def update_state(self, app_id: str, status: ProcessingStatus, data: dict = None) -> None:
        """Update application state with new processing status."""
        try:
            # Get current state
            current_state = self.get_state(app_id)

            if not current_state:
                # Create new state
                query = """
                INSERT INTO application_states
                (application_id, processing_status, submission_time)
                VALUES (%s, %s, NOW())
                """
                params = (app_id, status.value)
                self._execute_update(query, params)
            else:
                # Update existing state
                query = """
                UPDATE application_states
                SET processing_status = %s, last_updated = CURRENT_TIMESTAMP
                WHERE application_id = %s
                """
                params = (status.value, app_id)
                self._execute_update(query, params)

            # Store agent results in appropriate column
            if data:
                if status == ProcessingStatus.PROFILE_ANALYZED:
                    query = "UPDATE application_states SET profile_analysis = %s WHERE application_id = %s"
                    self._execute_update(query, (json.dumps(data), app_id))
                elif status == ProcessingStatus.RISK_ANALYZED:
                    query = "UPDATE application_states SET risk_analysis = %s WHERE application_id = %s"
                    self._execute_update(query, (json.dumps(data), app_id))
                elif status == ProcessingStatus.DECISION_MADE:
                    query = "UPDATE application_states SET decision_result = %s WHERE application_id = %s"
                    self._execute_update(query, (json.dumps(data), app_id))
                elif status == ProcessingStatus.NOTIFICATION_SENT:
                    query = "UPDATE application_states SET compliance_result = %s WHERE application_id = %s"
                    self._execute_update(query, (json.dumps(data), app_id))

        except Exception as e:
            print(f"❌ Error updating state: {e}")

    def save_decision(self, app_id: str, decision: dict) -> None:
        """Save loan decision to database."""
        try:
            # Update state to DECISION_MADE
            query_state = """
            UPDATE application_states
            SET processing_status = %s, decision_result = %s, last_updated = CURRENT_TIMESTAMP
            WHERE application_id = %s
            """
            self._execute_update(query_state, (ProcessingStatus.DECISION_MADE.value, json.dumps(decision), app_id))

            # Insert decision record
            query_decision = """
            INSERT INTO loan_decisions
            (application_id, status, interest_rate, recommendation, risk_factors, confidence, monthly_emi, conditions)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            status = VALUES(status),
            interest_rate = VALUES(interest_rate),
            recommendation = VALUES(recommendation),
            risk_factors = VALUES(risk_factors),
            confidence = VALUES(confidence),
            monthly_emi = VALUES(monthly_emi),
            conditions = VALUES(conditions),
            decision_time = CURRENT_TIMESTAMP
            """

            params = (
                app_id,
                decision.get('status', 'UNDER_REVIEW'),
                decision.get('interest_rate'),
                decision.get('recommendation', ''),
                json.dumps(decision.get('risk_factors', [])),
                decision.get('confidence', 0),
                decision.get('monthly_emi'),
                json.dumps(decision.get('conditions', []))
            )
            self._execute_update(query_decision, params)

        except Exception as e:
            print(f"❌ Error saving decision: {e}")

    def get_decision(self, app_id: str) -> Optional[dict]:
        """Get loan decision for application."""
        try:
            query = "SELECT * FROM loan_decisions WHERE application_id = %s"
            results = self._execute_query(query, (app_id,))
            if results:
                decision = dict(results[0])
                # Parse JSON fields
                if decision.get('risk_factors'):
                    try:
                        decision['risk_factors'] = json.loads(decision['risk_factors'])
                    except:
                        decision['risk_factors'] = []
                if decision.get('conditions'):
                    try:
                        decision['conditions'] = json.loads(decision['conditions'])
                    except:
                        decision['conditions'] = []
                # Convert Decimal to float for JSON serialization
                if decision.get('interest_rate'):
                    decision['interest_rate'] = float(decision['interest_rate'])
                if decision.get('confidence'):
                    decision['confidence'] = float(decision['confidence'])
                if decision.get('monthly_emi'):
                    decision['monthly_emi'] = float(decision['monthly_emi'])
                return decision
            return None
        except Exception as e:
            print(f"❌ Error retrieving decision: {e}")
            return None

    def get_application_with_decision(self, app_id: str) -> Optional[Dict]:
        """Get complete application with state and decision."""
        try:
            app = self.get_application(app_id)
            state = self.get_state(app_id)
            decision = self.get_decision(app_id)

            if app:
                return {
                    'application': dict(app),
                    'state': state,
                    'decision': decision
                }
            return None
        except Exception as e:
            print(f"❌ Error retrieving application with decision: {e}")
            return None

    def set_error_state(self, app_id: str, error: str) -> None:
        """Set error state for failed application."""
        try:
            query = """
            UPDATE application_states
            SET processing_status = %s, error_message = %s, last_updated = CURRENT_TIMESTAMP
            WHERE application_id = %s
            """
            self._execute_update(query, (ProcessingStatus.FAILED.value, error, app_id))
        except Exception as e:
            print(f"❌ Error setting error state: {e}")

    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            print("✅ Database connection closed")


# Global database instance
db = Database()
