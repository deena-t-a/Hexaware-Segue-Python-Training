import configparser
from pathlib import Path


class PropertyUtil:

    @staticmethod
    def get_property_string():
        config = configparser.ConfigParser()

        config_path = Path(__file__).resolve().parent.parent / "config.ini"

        if not config_path.exists():
            raise FileNotFoundError("config.ini file not found.")

        config.read(config_path)

        if "database" not in config:
            raise ValueError("Database configuration section is missing.")

        db = config["database"]

        driver = db.get("driver")
        hostname = db.get("hostname")
        database = db.get("database")
        trusted_connection = db.get("trusted_connection", "yes")
        encrypt = db.get("encrypt", "yes")
        trust_certificate = db.get(
            "trust_server_certificate", "yes"
        )

        if not driver or not hostname or not database:
            raise ValueError("Required database configuration is missing.")

        connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={hostname};"
            f"DATABASE={database};"
            f"Trusted_Connection={trusted_connection};"
            f"Encrypt={encrypt};"
            f"TrustServerCertificate={trust_certificate};"
        )

        return connection_string

    # Name used in the case study
    @staticmethod
    def getPropertyString():
        return PropertyUtil.get_property_string()
