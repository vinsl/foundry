"""Clients AWS des handlers (écrit par Claude). boto3 est fourni par le runtime Lambda."""


def client(service: str):
    import boto3  # importé ici pour que les tests tournent sans boto3

    return boto3.client(service)
