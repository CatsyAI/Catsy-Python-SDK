"""
This script provides an interactive interface for updating Catsy items.
It allows users to browse items, select attributes, and update their values
through a command-line interface with pagination support.
"""

# Standard library imports
import logging
import sys
import argparse
from datetime import datetime, timedelta
import json

# Local imports
from app.catsy import Catsy
from examples import config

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
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(ch)
    
    # Log script startup with visual separator
    logger.debug('==========================================')
    logger.debug("== Script Started. Logging Configured.  ==")
    logger.debug("== Interactive Item Update ==============")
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
        If no items are found, prompts for manual SKU entry
    """
    try:
        # Get items without any filters, using pagination
        response = catsy.item().get_items(filters=[], limit=limit, offset=offset)
        
        # Ensure we have a list of items
        items = response if isinstance(response, list) else []
        
        # If no items found, allow manual SKU entry
        if not items:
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
        
    Note:
        Formats each item's ID, SKU, and name into fixed-width columns
        Handles multilingual names by preferring English ('en') or first available
    """
    if not items:
        print("\nNo items to display.")
        return
    
    # Print table header
    print("\n" + "=" * 100)
    print("Available Items:")
    print("-" * 100)
    print(f"{'Index':<6} {'ID':<12} {'SKU':<20} {'Name':<60}")
    print("-" * 100)
    
    # Print each item's details
    for idx, item in enumerate(items, offset + 1):
        # Get and format item ID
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
            
        # Truncate fields to fit table
        item_id = item_id[:12]
        name = name[:58]
        sku = sku[:20]
        
        print(f"{idx:<6} {item_id:<12} {sku:<20} {name:<60}")
    
    # Print table footer with pagination info
    print("-" * 100)
    print(f"Total Items Shown: {len(items)} (Starting from index {offset + 1})")
    
    if show_pagination:
        print("\nOptions:")
        print("n - Next page")
        print("p - Previous page")
        print("Enter a number to select an item, 0 to enter SKU manually, or a pagination command (n/p):")

def get_attributes(catsy):
    """
    Retrieve available attributes from Catsy API.
    
    Args:
        catsy: Catsy API client instance
    
    Returns:
        list: List of available attributes if successful, empty list otherwise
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
        
    Note:
        Shows index, key, data type, and required status for each attribute
    """
    print("\nAvailable Attributes:")
    print("=" * 100)
    print(f"{'Index':<6} {'Key':<35} {'Data Type':<20} {'Required':<10}")
    print("-" * 100)
    
    for idx, attr in enumerate(attributes, 1):
        # Get attribute details with defaults for missing values
        key = str(attr.get('key', 'N/A'))[:35]
        
        # Get data type from either type or data_type field (match AI version)
        data_type = str(attr.get('data_type') or attr.get('dataType', 'N/A')).upper()[:20]
        
        # Check if field is required based on element.min_occurs (match AI version)
        element = attr.get('element', {})
        min_occurs = element.get('min_occurs', 0)
        required = 'Yes' if min_occurs >= 1 else 'No'
        
        print(f"{idx:<6} {key:<35} {data_type:<20} {required:<10}")
    
    print("-" * 100)
    print(f"Total Attributes: {len(attributes)}\n")

def update_item(item_id=None, attribute_key=None, attribute_value=None, locale=None):
    """
    Interactive function for updating Catsy items.
    
    Args:
        item_id (int, optional): ID of item to update
        attribute_key (str, optional): Key of attribute to update
        attribute_value (str, optional): New value for the attribute
        locale (str, optional): Locale for the update
        
    This function:
    1. Connects to Catsy API
    2. Gets or selects an item to update
    3. Gets or selects an attribute to modify
    4. Gets the new value for the attribute
    5. Updates the item with the new value
    """
    try:
        # Initialize Catsy client
        catsy = Catsy(config.TOKEN)
        offset = 0
        
        while True:
            # Get items for current page
            items = get_item_list(catsy, offset=offset)
            if not items and offset > 0:
                print("No more items to display.")
                offset = max(0, offset - 100)  # Go back to previous page
                items = get_item_list(catsy, offset=offset)
            
            # Display current page
            display_items(items, offset=offset)
            
            if not items:
                return
            
            # Handle pagination or item selection
            choice = input("> ").strip().lower()
            
            # Handle pagination commands
            if choice == 'n' and len(items) == 100:  # Next page
                offset += 100
                continue
            elif choice == 'p' and offset > 0:  # Previous page
                offset = max(0, offset - 100)
                continue
            
            try:
                index = int(choice)
                if index == 0:  # Manual SKU entry
                    print("\nEnter item SKU (number):")
                    number = input("> ").strip()
                    filters = [{
                        'key': 'number',
                        'operator': 'is',
                        'value': number
                    }]
                    items = catsy.item().get_items(filters=filters, limit=1, offset=0)
                    if not items:
                        print(f"\nNo item found with SKU: {number}")
                        continue
                    selected_item = items[0]
                elif 1 <= index <= offset + len(items):
                    selected_item = items[index - offset - 1]
                else:
                    print("Invalid choice. Please try again.")
                    continue
                
                # Display selected item details
                item_name = selected_item.get('name')
                if isinstance(item_name, dict):
                    item_name = item_name.get('en') or next(iter(item_name.values()))
                print("\n" + "=" * 80)
                print(f"Selected Item Details:")
                print("-" * 80)
                print(f"Name: {item_name}")
                print(f"SKU:  {selected_item['number']}")
                print(f"ID:   {selected_item['id']}")
                print("=" * 80 + "\n")
                logger.info(f"Selected item: {item_name} (SKU: {selected_item['number']})")
                
                # Get and display attributes if not provided
                if not attribute_key:
                    attributes = get_attributes(catsy)
                    if attributes:
                        display_attributes(attributes)
                        
                        # Get attribute selection from user
                        while True:
                            print("\nEnter the index number of the attribute to update (or 0 to enter key manually):")
                            try:
                                choice = int(input("> ").strip())
                                if choice == 0:
                                    print("\nEnter attribute key:")
                                    attribute_key = input("> ").strip()
                                    break
                                elif 1 <= choice <= len(attributes):
                                    attribute_key = attributes[choice-1]['key']
                                    break
                                else:
                                    print("Invalid choice. Please try again.")
                            except ValueError:
                                print("Please enter a valid number.")
                    else:
                        print("\nEnter attribute key:")
                        attribute_key = input("> ").strip()
                
                # Get new attribute value if not provided
                if not attribute_value:
                    print("\nEnter new value(s) for the attribute.")
                    print("For multiple values, separate them with commas:")
                    attribute_value = input("> ").strip()
                
                # Update the item with new value
                if item_id and attribute_key and attribute_value:
                    try:
                        # Attempt to update the item
                        if catsy.item().update_value(item_id, attribute_key, attribute_value, locale or config.LOCALE):
                            print(f"\nSuccess! Updated item '{item_name}'")
                            print(f"Attribute '{attribute_key}' updated with value: {attribute_value}")
                            return
                        else:
                            print("\nError: Failed to update item.")
                    except Exception as e:
                        print(f"\nError updating item: {str(e)}")
                        logger.error(f"Error updating item: {str(e)}")
                break
                
            except ValueError:
                print("Please enter a valid number.")
                
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
    except Exception as e:
        print(f"\nError: {str(e)}")
        logger.error(f"Error in update_item: {str(e)}")

def main():
    """
    Main entry point for the script.
    
    Processes command line arguments and initiates the interactive update process.
    Arguments:
    - item_id: ID of the item to update
    - attribute: Key of the attribute to update
    - value: New value for the attribute
    - locale: Locale for the update (defaults to config.LOCALE)
    """
    parser = argparse.ArgumentParser(description='Update Catsy items interactively.')
    parser.add_argument('--item-id', type=int, help='Item ID to update')
    parser.add_argument('--attribute', help='Attribute key to update')
    parser.add_argument('--value', help='New value for the attribute')
    parser.add_argument('--locale', help='Locale for the update')
    
    args = parser.parse_args()
    update_item(args.item_id, args.attribute, args.value, args.locale)

if __name__ == '__main__':
    main()