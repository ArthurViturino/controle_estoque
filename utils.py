import unicodedata

# Normalização de textos.
def normalizar_texto(texto):
    texto = unicodedata.normalize("NFD", texto)

    texto_sem_acentos = ""

    for caractere in texto:
        if unicodedata.category(caractere) != "Mn":
            texto_sem_acentos += caractere

    return texto_sem_acentos.lower().strip()