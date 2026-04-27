from werkzeug.security import generate_password_hash, check_password_hash

def hash_password(password):
    """Gera hash seguro da senha."""
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(stored_hash, password):
    """Verifica se a senha corresponde ao hash armazenado."""
    return check_password_hash(stored_hash, password)
