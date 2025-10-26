import redis
import logging
from .config import settings  # Import our new settings object

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    # Initialize the Redis client
    # decode_responses=True would decode from bytes to str automatically,
    # but we'll handle JSON manually for more control.
    redis_client = redis.Redis.from_url(
        settings.REDIS_URL,
        decode_responses=False 
    )
    
    # Test the connection
    redis_client.ping()
    logger.info("Successfully connected to Redis!")

except redis.exceptions.ConnectionError as e:
    logger.error(f"Failed to connect to Redis: {e}")
    logger.error("Please ensure Redis server is running at {settings.REDIS_URL}")
    # In a real app, you might want to exit or have a retry mechanism
    redis_client = None # Set to None so app can still run (but with errors)

except Exception as e:
    logger.error(f"An unexpected error occurred with Redis: {e}")
    redis_client = None

def get_redis():
    """
    Dependency to get the Redis client.
    In a real app, you might use a connection pool.
    For now, we return the single client instance.
    """
    if redis_client is None:
        logger.error("Redis client is not available.")
    return redis_client
