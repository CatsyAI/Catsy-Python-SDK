"""
This script provides an AI-powered interface for updating Catsy items.
It uses OpenAI's API to generate content and Catsy's API to manage items.
"""

# Standard library imports
import logging
import sys
from datetime import datetime

# Third-party imports
from openai import OpenAI

# Local imports
from app.catsy import Catsy
from examples import config

# Initialize OpenAI client with API key from config
client = OpenAI(api_key=config.OPENAI_API_KEY)

# Set up root logger for the application
logger = logging.getLogger()

def setup_logger():
    """
    Configure logging system with both file and console output.
    
    File Output:
    - Logs everything (DEBUG and above)
    - Includes timestamp and log level
    - Writes to 'catsy_update.log'
    
    Console Output:
    - Shows only INFO and above
    - Simplified format without timestamps
    """
    logger.setLevel(logging.DEBUG)
    FORMAT = "%(asctime)s [%(levelname)s] - %(message)s"
    DATE_FMT = '%m-%d %H:%M:%S'
    
    # Clear existing handlers to avoid duplicate logging
    logger.handlers = []
    
    # Set up file logging - detailed logs for debugging
    fh = logging.FileHandler('catsy_update.log')
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(FORMAT, DATE_FMT))
    logger.addHandler(fh)
    
    # Set up console logging - user-friendly output
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)  # Only show INFO and above in console
    ch.setFormatter(logging.Formatter("%(message)s"))  # Simpler format for console
    logger.addHandler(ch)
    
    # Log script startup with visual separator
    logger.debug('==========================================')
    logger.debug("== Script Started. Logging Configured.  ==")
    logger.debug("== AI Item Update =======================")
    logger.debug('==========================================')

def get_item_list(catsy, offset=0, limit=100):
    """
    Retrieve a paginated list of items from Catsy API.
    
    Args:
        catsy: Catsy API client instance
        offset (int): Starting position for pagination (default: 0)
        limit (int): Maximum number of items to return (default: 100)
    
    Returns:
        list: List of items if found
        
    Note:
        If no items are found on the first page (offset=0), prompts for manual SKU entry
    """
    try:
        # Fetch items from Catsy API with pagination
        response = catsy.item().get_items(filters=[], limit=limit, offset=offset)
        
        # Ensure response is a list, otherwise return empty list
        items = response if isinstance(response, list) else []
        
        # If no items found on first page, allow manual SKU entry
        if not items and offset == 0:
            print("\nNo items found.")
            print("Enter item SKU (number) or press Ctrl+C to exit:")
            number = input("> ").strip()
            if number:
                # Find item by SKU using v4 filter format
                filters = [{
                    'key': 'number',
                    'operator': 'is',
                    'value': number
                }]
                items = catsy.item().get_items(filters=filters, limit=1, offset=0)
            return items if items else []
        
        return items
    except Exception as e:
        print(f"\nError fetching items: {str(e)}")
        return []

def display_items(items, offset=0, show_pagination=True):
    """
    Display items in a formatted table with pagination support.
    
    Args:
        items (list): List of items to display
        offset (int): Starting index for pagination (default: 0)
        show_pagination (bool): Whether to show pagination options (default: True)
    """
    if not items:
        print("\nNo items to display.")
        return
    
    print("\n" + "=" * 100)
    print("Available Items:")
    print("-" * 100)
    print(f"{'Index':<6} {'ID':<12} {'SKU':<20} {'Name':<60}")
    print("-" * 100)
    
    for idx, item in enumerate(items, offset + 1):
        item_id = str(item.get('id', 'N/A') or 'N/A')
        sku = str(item.get('number', '') or '')
        
        # Handle name which might be None, a string, or a dict
        raw_name = item.get('name')
        if raw_name is None:
            name = 'N/A'
        elif isinstance(raw_name, dict):
            name = str(raw_name.get('en') or next(iter(raw_name.values())) or 'N/A')
        else:
            name = str(raw_name)
            
        # Truncate if needed
        item_id = item_id[:12]
        name = name[:58]
        sku = sku[:20]
        
        print(f"{idx:<6} {item_id:<12} {sku:<20} {name:<60}")
    
    print("-" * 100)
    print(f"Total Items Shown: {len(items)} (Starting from index {offset + 1})")
    
    if show_pagination and len(items) == 100:  # Show pagination options if there might be more items
        print("\nOptions:")
        print("n - Next page")
        print("p - Previous page")
        print("Enter a number to select an item, 0 to enter SKU manually, or a pagination command (n/p):")
    else:
        print("\nEnter the index number of the item to update (or 0 to enter SKU manually):")

def get_attributes(catsy):
    """
    Retrieve a list of available attributes from Catsy API.
    
    Args:
        catsy: Catsy API client instance
    
    Returns:
        list: List of attributes if found
    """
    try:
        return catsy.attribute().get_attributes()
    except Exception as e:
        print(f"\nError fetching attributes: {str(e)}")
        return []

def display_attributes(attributes):
    """
    Display attributes in a formatted table.
    
    Args:
        attributes (list): List of attributes to display
    """
    print("\nAvailable Attributes:")
    print("=" * 100)
    print(f"{'Index':<6} {'Key':<35} {'Data Type':<20} {'Required':<10}")
    print("-" * 100)
    
    for idx, attr in enumerate(attributes, 1):
        key = str(attr.get('key', 'N/A'))
        # Check both camelCase and snake_case versions of data_type
        data_type = str(attr.get('data_type') or attr.get('dataType', 'N/A')).upper()
        
        # Check if field is required based on element.min_occurs
        element = attr.get('element', {})
        min_occurs = element.get('min_occurs', 0)
        required = 'Yes' if min_occurs >= 1 else 'No'
        
        # Truncate if needed
        key = key[:34]
        data_type = data_type[:19]
        
        print(f"{idx:<6} {key:<35} {data_type:<20} {required:<10}")
    
    print("-" * 100)
    print(f"Total Attributes: {len(attributes)}\n")

def get_selected_attribute(attributes):
    """
    Get user-selected attribute key.
    
    Args:
        attributes (list): List of attributes to choose from
    
    Returns:
        str: Selected attribute key
    """
    display_attributes(attributes)
    
    while True:
        print("\nEnter the index number of the attribute to update (or 0 to enter key manually):")
        try:
            choice = int(input("> ").strip())
            if choice == 0:
                print("\nEnter attribute key:")
                return input("> ").strip()
            elif 1 <= choice <= len(attributes):
                return attributes[choice-1]['key']
            else:
                print("Invalid choice. Please try again.")
        except ValueError:
            print("Please enter a valid number.")
    return None

def generate_ai_content(prompt, current_value, product_name, product_sku):
    """
    Generate content using OpenAI API.
    
    Args:
        prompt (str): Prompt template for content generation
        current_value (str): Current value of the attribute
        product_name (str): Name of the product
        product_sku (str): SKU of the product
    
    Returns:
        str: Generated content
    """
    try:
        formatted_prompt = prompt.format(
            current_value=current_value,
            product_name=product_name,
            product_sku=product_sku
        )
        
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            temperature=config.OPENAI_TEMPERATURE,
            messages=[
                {"role": "system", "content": "You are a professional content writer specializing in e-commerce product descriptions."},
                {"role": "user", "content": formatted_prompt}
            ]
        )
        
        content = response.choices[0].message.content.strip()
        
        # Clean up the response
        # Remove quotes if present
        content = content.strip('"\'')
        
        # Remove product name and SKU if they were included
        content = content.replace(f"{product_name} ", "")
        content = content.replace(f"{product_sku} ", "")
        content = content.replace(f"(SKU: {product_sku})", "")
        content = content.replace(f"({product_sku})", "")
        
        # Clean up any leftover artifacts
        content = content.strip(" -:")
        
        return content
        
    except Exception as e:
        logger.error(f"Error generating AI content: {str(e)}")
        return None

def update_item_with_ai(item_id=None, attribute_key=None):
    """
    Interactive item update function with AI-generated content.
    
    Args:
        item_id (int): ID of the item to update (optional)
        attribute_key (str): Key of the attribute to update (optional)
    
    This function:
    1. Connects to Catsy API
    2. Gets or selects an item to update
    3. Gets or selects an attribute to modify
    4. Uses AI to generate new content
    5. Updates the item with the new content
    """
    try:
        # Initialize Catsy client with API token
        catsy = Catsy(config.TOKEN)
        offset = 0
        
        # Get item to update - either by ID or from list
        while True:
            if item_id:
                # If item_id provided, fetch specific item
                try:
                    item = catsy.item().get_item(item_id)
                    if not item:
                        raise Exception(f"Item with ID {item_id} not found")
                    items = [item]
                    break
                except Exception as e:
                    logger.error(f"Error fetching item {item_id}: {str(e)}")
                    return
            
            # If no item_id, show paginated list for selection
            items = get_item_list(catsy, offset)
            if not items:
                return
            
            display_items(items, offset)
            choice = input("> ").strip().lower()
            
            # Handle pagination commands
            if choice == 'n':
                offset += 100
                continue
            elif choice == 'p':
                offset = max(0, offset - 100)
                continue
            
            # Handle item selection
            try:
                index = int(choice)
                if index == 0:
                    # Manual SKU entry
                    print("\nEnter item SKU (number):")
                    sku = input("> ").strip()
                    if not sku:
                        return
                    
                    # Search for item by SKU
                    response = catsy.item().get_items(filters=[{"field": "sku", "value": sku}])
                    items = response if isinstance(response, list) else []
                    if not items:
                        print(f"\nNo item found with SKU: {sku}")
                        continue
                    break
                
                # Validate selection index
                if 1 <= index <= len(items):
                    break
                print("\nInvalid selection. Please try again.")
            except ValueError:
                print("\nInvalid input. Please enter a number or pagination command (n/p).")
        
        # Get selected item
        item = items[0] if len(items) == 1 else items[index - 1]
        logger.info(f"\nSelected item: {item['name']} (SKU: {item['number']})")
        
        # Get available attributes
        attributes = get_attributes(catsy)
        if not attributes:
            return
        
        # Get attribute to update
        if attribute_key:
            # If attribute_key provided, find it in the list
            attribute = next((a for a in attributes if a['key'] == attribute_key), None)
            if not attribute:
                logger.error(f"Attribute {attribute_key} not found")
                return
        else:
            # Let user select attribute
            attribute_key = get_selected_attribute(attributes)
            if not attribute_key:
                return
            attribute = next((a for a in attributes if a['key'] == attribute_key), None)
        
        # Get current value of the attribute
        current_value = item.get(attribute_key, '')
        logger.info(f"\nCurrent value of {attribute_key}: {current_value}")
        
        # Generate new content using AI
        new_value = generate_ai_content(
            "Generate a concise and accurate {attribute_key} for this product.\n"
            "Current value: {current_value}\n"
            "Product name: {product_name}\n"
            "Product SKU: {product_sku}\n"
            "Keep the tone professional and factual.",
            current_value,
            item['name'],
            item['number']
        )
        
        if not new_value:
            return
        
        # Confirm update with user
        print(f"\nNew value for {attribute_key}:")
        print("=" * 80)
        print(new_value)
        print("=" * 80)
        print("\nDo you want to update the item with this value? (y/n)")
        
        if input("> ").strip().lower() != 'y':
            print("\nUpdate cancelled.")
            return
        
        # Update item with new value
        try:
            catsy.item().update_item(item['id'], {attribute_key: new_value})
            logger.info(f"\nSuccessfully updated {attribute_key} for item {item['number']}")
        except Exception as e:
            logger.error(f"Error updating item: {str(e)}")
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")

if __name__ == "__main__":
    """
    Main execution block:
    1. Sets up logging
    2. Processes command line arguments for item_id and attribute_key
    3. Runs the interactive update process
    """
    # Initialize logging
    setup_logger()
    
    # Process command line arguments
    item_id = int(sys.argv[1]) if len(sys.argv) > 1 else None
    attribute_key = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Run the interactive update process
    update_item_with_ai(item_id, attribute_key)