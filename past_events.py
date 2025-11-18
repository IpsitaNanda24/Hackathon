"""Past Storm Events from BigQuery"""
import os
from typing import Optional
from google.cloud import bigquery
from google.oauth2 import service_account

# Mapping of state codes to full state names
STATE_CODE_TO_NAME = {
    "AL": "ALABAMA", "AK": "ALASKA", "AZ": "ARIZONA", "AR": "ARKANSAS",
    "CA": "CALIFORNIA", "CO": "COLORADO", "CT": "CONNECTICUT", "DE": "DELAWARE",
    "FL": "FLORIDA", "GA": "GEORGIA", "HI": "HAWAII", "ID": "IDAHO",
    "IL": "ILLINOIS", "IN": "INDIANA", "IA": "IOWA", "KS": "KANSAS",
    "KY": "KENTUCKY", "LA": "LOUISIANA", "ME": "MAINE", "MD": "MARYLAND",
    "MA": "MASSACHUSETTS", "MI": "MICHIGAN", "MN": "MINNESOTA", "MS": "MISSISSIPPI",
    "MO": "MISSOURI", "MT": "MONTANA", "NE": "NEBRASKA", "NV": "NEVADA",
    "NH": "NEW HAMPSHIRE", "NJ": "NEW JERSEY", "NM": "NEW MEXICO", "NY": "NEW YORK",
    "NC": "NORTH CAROLINA", "ND": "NORTH DAKOTA", "OH": "OHIO", "OK": "OKLAHOMA",
    "OR": "OREGON", "PA": "PENNSYLVANIA", "RI": "RHODE ISLAND", "SC": "SOUTH CAROLINA",
    "SD": "SOUTH DAKOTA", "TN": "TENNESSEE", "TX": "TEXAS", "UT": "UTAH",
    "VT": "VERMONT", "VA": "VIRGINIA", "WA": "WASHINGTON", "WV": "WEST VIRGINIA",
    "WI": "WISCONSIN", "WY": "WYOMING", "DC": "DISTRICT OF COLUMBIA"
}


def get_past_events(city: str, state: str) -> dict:
    """Get past storm events for a city and state from BigQuery
    
    Args:
        city: City name (e.g., "San Jose")
        state: State code (e.g., "CA")
        
    Returns:
        Dictionary with past events information
    """
    try:
        # Initialize BigQuery client
        # Use service account if GOOGLE_APPLICATION_CREDENTIALS is set
        # Otherwise, use default credentials
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        
        if not project_id:
            return {
                "found": False,
                "error": "GOOGLE_CLOUD_PROJECT environment variable not set",
                "message": "Please set GOOGLE_CLOUD_PROJECT in your .env file",
                "city": city,
                "state": state,
                "events": []
            }
        
        if credentials_path and os.path.exists(credentials_path):
            credentials = service_account.Credentials.from_service_account_file(
                credentials_path
            )
            client = bigquery.Client(credentials=credentials, project=project_id)
        else:
            # Use default credentials (works in Cloud Run, local gcloud auth)
            client = bigquery.Client(project=project_id)
        
        # Query the storm events table
        # Use fully qualified table name: project_id.dataset.table
        full_table_name = f"{project_id}.storm_events.events_list_by_city"
        
        # Convert state code to full state name if needed
        # The table uses full state names like "CALIFORNIA" instead of "CA"
        state_upper = state.upper()
        if len(state_upper) == 2 and state_upper in STATE_CODE_TO_NAME:
            # User provided state code, convert to full name
            state_query = STATE_CODE_TO_NAME[state_upper]
        else:
            # User provided full name or unknown, use as-is
            state_query = state_upper
        
        query = f"""
            SELECT STATE, CITY, PAST_EVENTS
            FROM `{full_table_name}`
            WHERE UPPER(CITY) = UPPER(@city)
              AND UPPER(STATE) = UPPER(@state)
            LIMIT 1
        """
        
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("city", "STRING", city),
                bigquery.ScalarQueryParameter("state", "STRING", state_query),
            ]
        )
        
        # Execute query
        query_job = client.query(query, job_config=job_config)
        results = list(query_job.result())
        
        if not results:
            return {
                "found": False,
                "message": f"No storm event history found for {city}, {state_query}. The table may not have data for this location.",
                "city": city,
                "state": state_query,
                "events": [],
            }
        
        # Parse results
        row = results[0]
        past_events = row.PAST_EVENTS if row.PAST_EVENTS else []
        
        # Handle both string and list formats
        if isinstance(past_events, str):
            # If it's stored as a comma-separated string
            events_list = [event.strip() for event in past_events.split(',') if event.strip()]
        elif isinstance(past_events, list):
            events_list = past_events
        else:
            events_list = []
        
        return {
            "found": True,
            "city": row.CITY,
            "state": row.STATE,
            "events": events_list,
            "event_count": len(events_list)
        }
        
    except Exception as e:
        import sys, traceback
        # Log error to stderr for debugging
        error_details = traceback.format_exc()
        print(f"[ERROR] BigQuery: {str(e)}", file=sys.stderr)
        
        return {
            "found": False,
            "error": str(e),
            "message": f"Error querying storm events: {str(e)}",
            "city": city,
            "state": state,
            "events": []
        }


def get_past_events_by_location(lat: Optional[float] = None, lon: Optional[float] = None,
                                zip_code: Optional[str] = None, city: Optional[str] = None,
                                state: Optional[str] = None, country_code: str = "us") -> dict:
    """Get past storm events for a location (wrapper for geocoding support)
    
    Args:
        lat: Latitude (for future geocoding)
        lon: Longitude (for future geocoding)
        zip_code: ZIP code (for future geocoding)
        city: City name
        state: State code
        country_code: Country code (default: "us")
        
    Returns:
        Dictionary with past events information
    """
    # For now, require city and state
    if not city or not state:
        return {
            "found": False,
            "error": "City and state are required for storm event lookup",
            "events": []
        }
    
    # Only support US locations
    if country_code.lower() != "us":
        return {
            "found": False,
            "message": "Storm event data only available for US locations",
            "events": []
        }
    
    return get_past_events(city, state)

