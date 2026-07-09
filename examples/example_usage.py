#!/usr/bin/env python
"""Example usage of the Data Validation Framework."""

from src.validator import DataValidator


def main():
    """
    Main function demonstrating framework usage.
    """
    print("="*80)
    print("Data Validation Framework - Example Usage")
    print("="*80)
    print()
    
    # Initialize validator
    print("1. Initializing validator...")
    validator = DataValidator(
        source_dir='data/source',
        target_dir='data/target',
        config_path='config/validation_config.yaml'
    )
    print("   ✓ Validator initialized")
    print()
    
    # Run validation
    print("2. Running validation...")
    results = validator.validate()
    print("   ✓ Validation complete")
    print()
    
    # Display summary
    print("3. Validation Summary:")
    summary = validator.get_summary()
    for key, value in summary.items():
        print(f"   {key}: {value}")
    print()
    
    # Generate and save report
    print("4. Generating report...")
    validator.generate_report('validation_report.txt')
    print()
    
    # Export detailed results if there are discrepancies
    if validator.results.get('discrepancies'):
        print("5. Exporting discrepancies...")
        validator.export_results('discrepancies.csv')
        print()
    
    # Print report preview
    print("6. Report Preview:")
    print("-"*80)
    with open('validation_report.txt', 'r') as f:
        print(f.read())
    print("-"*80)
    print()
    print("✓ Example completed successfully!")


if __name__ == '__main__':
    main()
