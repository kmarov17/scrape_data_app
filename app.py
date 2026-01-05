import streamlit as st
import streamlit.components.v1 as components
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from utils import scrape_data, get_data_from_csv



st.set_page_config(
    page_title="Scrape Data App",
    layout="wide"
)

st.sidebar.title("Navigation")
page = st.sidebar.selectbox(
    "Options",
    [
        "Accueil",
        "Scraper les données",
        "Télécharger les données",
        "Dashboard des données",
        "Évaluer l'application"
    ]
)

# Page d'accueil
if page == "Accueil":
    st.title("Scrape Data App")
    st.markdown("""
    ### Bienvenue sur **Scrape Data App**
    
    Cette application vous permet de :
    - Scraper des données (voitures, motos, location de voitures)
    - Visualiser les données sous forme de tableaux
    - Explorer les données via un dashboard
    - Évaluer l’application via des formulaires externes
    """)

elif page == "Scraper les données":
    st.title("Scraper les données")

    nb_pages = st.number_input(
        "Nombre de pages à scraper",
        min_value=1,
        value=1
    )

    if "df_scrape" not in st.session_state:
        st.session_state.df_scrape = None

    if "scrape_type" not in st.session_state:
        st.session_state.scrape_type = None

    if "is_loading" not in st.session_state:
        st.session_state.is_loading = False

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button(
            "Scraper voitures",
            disabled=st.session_state.is_loading
        ):
            st.session_state.is_loading = True
            with st.spinner("Scraping des voitures en cours..."):
                st.session_state.df_scrape = scrape_data(1, nb_pages)
                st.session_state.scrape_type = f"Données voitures, {len(st.session_state.df_scrape)} lignes récupérées"
            st.session_state.is_loading = False

    with col2:
        if st.button(
            "Scraper motos",
            disabled=st.session_state.is_loading
        ):
            st.session_state.is_loading = True
            with st.spinner("Scraping des motos en cours..."):
                st.session_state.df_scrape = scrape_data(2, nb_pages)
                st.session_state.scrape_type = f"Données motos, {len(st.session_state.df_scrape)} lignes récupérées"
            st.session_state.is_loading = False

    with col3:
        if st.button(
            "Scraper location voitures",
            disabled=st.session_state.is_loading
        ):
            st.session_state.is_loading = True
            with st.spinner("Scraping des locations en cours..."):
                st.session_state.df_scrape = scrape_data(3, nb_pages)
                st.session_state.scrape_type = f"Données location voitures, {len(st.session_state.df_scrape)} lignes récupérées"
            st.session_state.is_loading = False

    if st.session_state.df_scrape is not None:
        st.markdown("---")
        st.subheader(st.session_state.scrape_type)
        st.dataframe(
            st.session_state.df_scrape,
            use_container_width=True,
            hide_index=True
        )

elif page == "Télécharger les données":
    st.title("Télécharger les données")

    # Initialisation du state
    if "df_download" not in st.session_state:
        st.session_state.df_download = None

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Charger voitures"):
            st.session_state.df_download = get_data_from_csv(1)

    with col2:
        if st.button("Charger motos"):
            st.session_state.df_download = get_data_from_csv(2)

    with col3:
        if st.button("Charger location voitures"):
            st.session_state.df_download = get_data_from_csv(3)

    if st.session_state.df_download is not None:
        st.markdown("---")
        st.subheader("Données chargées")
        st.dataframe(
            st.session_state.df_download,
            use_container_width=True,
            hide_index=True
        )

elif page == "Dashboard des données":
    st.title("Dashboard des données")

    df = get_data_from_csv(1, dashboard=True)

    st.subheader("Top 5 des marques les plus chères")
    fig, ax = plt.subplots()
    df.groupby("brand")["price"].mean().nlargest(5).plot(kind="bar", ax=ax)
    ax.set_ylabel("Prix moyen (FCFA)")
    ax.yaxis.set_major_formatter(
        ticker.StrMethodFormatter('{x:,.0f}')
    )
    st.pyplot(fig)

    st.subheader("Prix moyen par marque")
    fig, ax = plt.subplots()
    df.groupby("brand")["price"].mean().plot(kind="bar", ax=ax)
    ax.set_ylabel("Prix (FCFA)")
    ax.yaxis.set_major_formatter(
        ticker.StrMethodFormatter('{x:,.0f}')
    )
    st.pyplot(fig)

    st.subheader("Top 5 des marques les plus fréquentes")
    fig, ax = plt.subplots()
    df["brand"].value_counts().nlargest(5).plot(kind="bar", ax=ax)
    ax.set_ylabel("Nombre d'annonces")
    st.pyplot(fig)

elif page == "Évaluer l'application":
    st.title("Évaluer l'application")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Évaluer via Google Forms"):
            components.html(
                """
                <script>
                    window.open(
                        "https://docs.google.com/forms/d/e/1FAIpQLSfz-9myZryXwhueBLJUyTbAW74lUefVhab--PcHTqg9O9mX7Q/viewform?usp=dialog",
                        "_blank"
                    );
                </script>
                """,
                height=0
            )

    with col2:
        if st.button("Évaluer via KoboToolbox"):
            components.html(
                """
                <script>
                    window.open(
                        "https://ee.kobotoolbox.org/single/8290e9fa227508bb5233c61a4ccff47e",
                        "_blank"
                    );
                </script>
                """,
                height=0
            )
