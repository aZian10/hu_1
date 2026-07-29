ERROR_TYPES = {
    "crash": ["cierra", "crash", "cierre", "falla", "detiene", "reinicia", "bloquea"],
    "performance": ["lento", "lenta", "tarda", "congela", "pesado", " Memory"],
    "ui": ["pantalla", "botón", "interfaz", "menú", "visualiza", "muestra"],
    "network": ["conexión", "red", "internet", "servidor", "wifi", "offline"],
    "authentication": ["sesión", "login", "contraseña", "acceso", "usuario"],
}

COMPONENTS = {
    "profile_picture_upload": ["foto de perfil", "avatar", "galería", "subir foto"],
    "login": ["iniciar sesión", "login", "acceder", "autenticar"],
    "checkout": ["pagar", "checkout", "compra", "carrito"],
    "search": ["búsqueda", "buscar", "resultados"],
    "navigation": ["navegar", "menú", "pantalla principal"],
}


def classify_review(text: str) -> dict:
    text_lower = text.lower()

    error_type = "general"
    for etype, keywords in ERROR_TYPES.items():
        if any(kw in text_lower for kw in keywords):
            error_type = etype
            break

    component = "unknown"
    for comp, keywords in COMPONENTS.items():
        if any(kw in text_lower for kw in keywords):
            component = comp
            break

    severity = "low"
    urgent_words = ["cierra", "crash", "falla", "error", "urgente", "pierdo"]
    if any(w in text_lower for w in urgent_words):
        severity = "high"
    elif any(
        w in text_lower
        for w in ["lento", "tarda", "molesta", "inconveniente"]
    ):
        severity = "medium"

    return {"error_type": error_type, "component": component, "severity": severity}
