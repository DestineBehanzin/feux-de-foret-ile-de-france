"""Accès à l'entrepôt PostgreSQL pour la restitution Streamlit.

La connexion est lue dans la variable DATABASE_URL (la même que celle du pipeline).
Les résultats sont gardés en cache 5 minutes pour ne pas interroger la base à chaque clic.
"""
import os

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text


@st.cache_resource
def moteur():
    return create_engine(os.environ["DATABASE_URL"])


@st.cache_data(ttl=300)
def requete(sql: str, **parametres) -> pd.DataFrame:
    with moteur().connect() as connexion:
        return pd.read_sql(text(sql), connexion, params=parametres)
