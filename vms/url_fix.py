import base64

def encode_guac_client_id(connection_id: int, datasource: str = "mysql") -> str:
    """
    Encodes a Guacamole connectionId + datasource into the Base64 string
    used in client URLs (like MjAAYwBteXNxbA).
    """
    # Guacamole uses: f"{connection_id}\0c\0{datasource}"
    raw = f"{connection_id}\0c\0{datasource}".encode("utf-8")
    return base64.b64encode(raw).decode("utf-8")
