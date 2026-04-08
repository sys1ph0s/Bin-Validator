import argparse
import sys
import os
import csv
from datetime import datetime

def main():
    # CLI Arguments & Input Files
    parser = argparse.ArgumentParser(description="Filter credit card numbers based on a list of Bank Identification Numbers (BINs).")

    # Generate dynamic default filename prefix
    current_date = datetime.now().strftime('%d_%m_%Y')
    default_filename_base = f"cards_{current_date}"

    # Define the required arguments
    parser.add_argument(
        '-b', '--bins',
        required=True,
        help="Path to the input file containing BINS (Source of Truth). Supports .txt and .csv"
    )
    parser.add_argument(
        '-n', '--new_cards',
        required=True,
        help="Path to the input file containing new cards to check. Supports .txt and .csv"
    )
    parser.add_argument(
        '-o', '--output',
        default=None,
        help=f"Path to the output file. Defaults to {default_filename_base}.[txt/csv]"
    )
    parser.add_argument(
        '-e', '--export_format',
        choices=['txt', 'csv'],
        default='txt',
        help="Format for the output file (txt or csv). Default is txt."
    )

    # Parse the arguments provided by the user
    args = parser.parse_args()

    # Validation: Ensure inputs are .txt or .csv files
    valid_extensions = ('.txt', '.csv')
    if not args.bins.lower().endswith(valid_extensions) or not args.new_cards.lower().endswith(valid_extensions):
        print("Error: Input files must be text (.txt) or csv (.csv) files.")
        sys.exit(1)

    # Determine output filename if not provided
    output_filename = args.output
    if output_filename is None:
        output_filename = f"{default_filename_base}.{args.export_format}"

    # Error Handling: File Validation
    try:
        # Step A: Load BINS
        print(f"Loading BINs from: {args.bins}")
        valid_bins = []
        
        # Initialize counters for specific BIN lengths
        bins_6_digits = 0
        bins_8_digits = 0
        bins_9_digits = 0

        with open(args.bins, 'r', encoding='utf-8') as bin_file:
            # Check extension to determine how to read
            if args.bins.lower().endswith('.csv'):
                csv_reader = csv.reader(bin_file)
                for row in csv_reader:
                    for item in row:
                        # Clean whitespace AND leading single quotes (Excel artifact)
                        clean_item = item.strip().lstrip("'")
                        if clean_item:
                            valid_bins.append(clean_item)
            else:
                # Standard TXT reading
                for line in bin_file:
                    # Clean whitespace AND leading single quotes
                    clean_line = line.strip().lstrip("'")
                    if clean_line:
                        valid_bins.append(clean_line)

        # Count BIN lengths after loading (simplifies logic for mixed sources)
        for b in valid_bins:
            length = len(b)
            if length == 6:
                bins_6_digits += 1
            elif length == 8:
                bins_8_digits += 1
            elif length == 9:
                bins_9_digits += 1

        if not valid_bins:
            print("Warning: No valid BINs found in the provided file.")

        # Step B: Process Cards
        print(f"Processing cards from: {args.new_cards}")
        matched_cards = []
        seen_cards = set()  # Set to track unique cards for duplicate filtering
        total_cards_scanned = 0 

        bins_tuple = tuple(valid_bins)

        with open(args.new_cards, 'r', encoding='utf-8') as cards_file:
            for line in cards_file:
                # Clean whitespace AND leading single quotes from the card line
                clean_line = line.strip().lstrip("'")
                
                if clean_line:
                    total_cards_scanned += 1
                    
                    # Logic: Check if the current card line starts with any BIN
                    if clean_line.startswith(bins_tuple):
                        if clean_line not in seen_cards:
                            matched_cards.append(clean_line)
                            seen_cards.add(clean_line)

        # Step C: Output
        print(f"Writing matches to: {output_filename}")

        with open(output_filename, 'w', newline='', encoding='utf-8') as out_file:
            if args.export_format == 'csv':
                writer = csv.writer(out_file)
                # Write each card as a single row.
                for card in matched_cards:
                    writer.writerow([card])
            else:
                # Standard TXT writing
                for card in matched_cards:
                    out_file.write(card + '\n')

        # Report
        print("\n" + "=" * 50)
        print(f"{'BIN FILTER REPORT':^50}")
        print("=" * 50)
        print(f" All BINs in our Inventory:     {len(valid_bins):>8}")
        print("   Where:")
        print(f"   > 6 Digit BINs:              {bins_6_digits:>8}")
        print(f"   > 8 Digit BINs:              {bins_8_digits:>8}")
        print(f"   > 9 Digit BINs:              {bins_9_digits:>8}")
        print("-" * 50)
        print(f" Total new cards scanned:       {total_cards_scanned:>8}")
        print(f" Success! Found matching cards: {len(matched_cards):>8}")
        print("=" * 50)
        print(f" Results saved to: {output_filename}")
        print("\n")

    except FileNotFoundError as e:
        print(f"Error: The file '{e.filename}' was not found. Please check the path and try again.")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()