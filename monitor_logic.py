from datetime import datetime, timedelta
import db_utils
from sqlalchemy import text
import notifier

def check_monitor(config, settings):
    try:
        engine = db_utils.get_engine(
            config.db_type, config.db_host, config.db_port,
            config.db_user, config.db_password, config.db_name
        )
        
        threshold_time = datetime.now() - timedelta(hours=config.threshold_hours)
        
        # Use text() for raw SQL to be flexible across DB types
        query = text(f"""
            SELECT * FROM {config.table_name} 
            WHERE {config.status_column} = :status_val 
            AND {config.timestamp_column} <= :threshold
        """)
        
        with engine.connect() as conn:
            result = conn.execute(query, {
                "status_val": config.status_value,
                "threshold": threshold_time
            })
            pending_jobs = result.fetchall()
            
            if pending_jobs:
                # Convert results to list of dicts for the notifier
                details = []
                for row in pending_jobs:
                    row_dict = dict(row._mapping)
                    details.append({
                        'id': row_dict.get(config.id_column, 'N/A'),
                        'timestamp': row_dict.get(config.timestamp_column, 'N/A')
                    })
                
                # Check cooldown: Only notify if we haven't notified recently 
                # (cooldown = threshold_hours to avoid spamming)
                should_notify = True
                if config.last_notified:
                    cooldown_time = datetime.now() - timedelta(hours=config.threshold_hours)
                    if config.last_notified > cooldown_time:
                        should_notify = False

                if should_notify and settings:
                    notifier.send_alert(
                        config.notification_email,
                        config.name,
                        len(pending_jobs),
                        details[:10],
                        settings.sendgrid_api_key,
                        settings.from_email
                    )
                    return True, len(pending_jobs), True # Success, Count, Notified
                
                return True, len(pending_jobs), False # Success, Count, Not Notified
            
            return True, 0, False
    except Exception as e:
        print(f"Error checking monitor {config.name}: {e}")
        return False, str(e), False
