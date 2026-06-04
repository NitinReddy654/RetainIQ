def check(scan_name, checks_subpath=None, data_source="retainiq", project_root="include"):
    """Run a Soda Core scan against RetainIQ BigQuery datasets."""
    from soda.scan import Scan

    print(f"Running Soda scan: {scan_name}")
    config_file = f"{project_root}/soda/configuration.yml"
    checks_path = f"{project_root}/soda/checks"
    if checks_subpath:
        checks_path += f"/{checks_subpath}"

    scan = Scan()
    scan.set_verbose()
    scan.add_configuration_yaml_file(config_file)
    scan.set_data_source_name(data_source)
    scan.add_sodacl_yaml_files(checks_path)
    scan.set_scan_definition_name(scan_name)

    result = scan.execute()
    print(scan.get_logs_text())

    if result != 0:
        raise ValueError(f"Soda scan failed: {scan_name}")

    return result
