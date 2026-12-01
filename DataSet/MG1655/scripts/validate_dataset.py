"""
Validate dataset entries for verifiability
Check that all expected_results contain concrete, verifiable values
"""
import json

def check_verifiability(entry):
    """
    Check if an entry's expected_results can be used for validation
    Returns (is_verifiable, issues_list)
    """
    issues = []
    exp_type = entry['experiment_type']
    expected = entry['expected_results']
    
    # Check FBA entries
    if exp_type == 'FBA':
        if 'value' not in expected:
            issues.append("Missing 'value' field")
        elif isinstance(expected['value'], str):
            if 'file' in expected['value'].lower() or 'see' in expected['value'].lower():
                issues.append(f"Value references a file instead of actual data: {expected['value']}")
        elif isinstance(expected['value'], dict):
            if 'growth_rate' not in expected['value']:
                issues.append("FBA entry missing 'growth_rate' in value")
            elif not isinstance(expected['value']['growth_rate'], (int, float)):
                issues.append(f"growth_rate is not a number: {expected['value']['growth_rate']}")
        else:
            issues.append(f"Unexpected value type: {type(expected['value'])}")
    
    # Check Gene Knockout entries
    elif exp_type == 'GeneKnockout':
        if 'value' not in expected:
            issues.append("Missing 'value' field")
        elif expected['value'] not in ['essential', 'non-essential']:
            issues.append(f"Gene knockout value should be 'essential' or 'non-essential', got: {expected['value']}")
    
    # Check Phenotype Prediction entries
    elif exp_type == 'PhenotypePrediction':
        if 'value' not in expected:
            issues.append("Missing 'value' field")
        # Should have growth/no-growth or numeric growth rate
        elif isinstance(expected['value'], str):
            if expected['value'].lower() not in ['growth', 'no-growth', 'no growth']:
                issues.append(f"Phenotype value unclear: {expected['value']}")
        elif not isinstance(expected['value'], (int, float, dict)):
            issues.append(f"Unexpected value type for phenotype: {type(expected['value'])}")
    
    return len(issues) == 0, issues

def main():
    """Validate all dataset entries"""
    print("="*80)
    print("DATASET VERIFIABILITY VALIDATION")
    print("="*80)
    
    # Load complete dataset
    with open('../MG1655_dataset.json', 'r') as f:
        dataset = json.load(f)
    
    entries = dataset['entries']
    total = len(entries)
    verifiable = 0
    issues_by_entry = {}
    
    print(f"\nChecking {total} entries...\n")
    
    for entry in entries:
        is_verifiable, issues = check_verifiability(entry)
        if is_verifiable:
            verifiable += 1
            print(f"✓ {entry['entry_id']:25s} - VERIFIABLE")
        else:
            print(f"✗ {entry['entry_id']:25s} - ISSUES:")
            for issue in issues:
                print(f"    - {issue}")
            issues_by_entry[entry['entry_id']] = issues
    
    print(f"\n{'='*80}")
    print(f"VALIDATION RESULTS")
    print(f"{'='*80}")
    print(f"Total entries: {total}")
    print(f"Verifiable: {verifiable}")
    print(f"With issues: {total - verifiable}")
    print(f"Pass rate: {100 * verifiable / total:.1f}%")
    
    if issues_by_entry:
        print(f"\n{'='*80}")
        print(f"ISSUES SUMMARY")
        print(f"{'='*80}")
        for entry_id, issues in issues_by_entry.items():
            print(f"\n{entry_id}:")
            for issue in issues:
                print(f"  - {issue}")
    else:
        print(f"\n✓ ALL ENTRIES ARE VERIFIABLE!")
        print(f"  Each entry contains concrete values that can be used to validate")
        print(f"  computational results from the metabolic model system.")
    
    # Check specific examples
    print(f"\n{'='*80}")
    print(f"SAMPLE EXPECTED RESULTS (for validation)")
    print(f"{'='*80}")
    
    # FBA sample
    fba_entry = next(e for e in entries if e['experiment_type'] == 'FBA')
    print(f"\n[FBA Example - {fba_entry['entry_id']}]")
    print(f"Expected growth rate: {fba_entry['expected_results']['value']['growth_rate']} 1/hr")
    print(f"Expected EX_glc: {fba_entry['expected_results']['value']['exchange_fluxes']['EX_glc']} mmol/gDW/hr")
    print(f"Expected EX_co2: {fba_entry['expected_results']['value']['exchange_fluxes']['EX_co2']} mmol/gDW/hr")
    print(f"→ System can compare these values with computed results")
    
    # Gene Knockout sample
    gk_entry = next(e for e in entries if e['experiment_type'] == 'GeneKnockout')
    print(f"\n[Gene Knockout Example - {gk_entry['entry_id']}]")
    print(f"Gene: {gk_entry['experimental_setup']['gene_knockouts'][0]}")
    print(f"Expected essentiality: {gk_entry['expected_results']['value']}")
    print(f"→ System can check if knockout results in growth > 0.01 1/hr")
    
    print(f"\n{'='*80}\n")
    
    return verifiable == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

