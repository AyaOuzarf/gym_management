console.log("Sanity check!");

// Obtenir la clé publique de Stripe
fetch("/payments/config/")
  .then((result) => result.json())
  .then((data) => {
    const stripe = Stripe(data.publicKey);  // Initialiser Stripe.js avec la clé publique

    // Ajouter l'événement au bouton de paiement
    document.querySelector("#submitBtn").addEventListener("click", () => {
      // Faire une requête pour obtenir l'ID de session Checkout
      fetch("/payments/create-checkout-session/", {
        method: "POST"
      })
      
      .then((result) => result.json())
      .then((data) => {
        if (data.id) {
          // Rediriger l'utilisateur vers la page de paiement Stripe avec l'ID de session
          stripe.redirectToCheckout({ sessionId: data.id })
            .then((res) => {
              console.log(res);  // Vérification de la redirection
            })
            .catch((error) => console.error('Erreur de redirection vers Checkout:', error));
        } else {
          console.error('Erreur de création de session de paiement:', data.error);
        }
      })
      .catch((error) => console.error('Erreur lors de la création de la session de paiement:', error));
    });
  })
  .catch((error) => console.error('Erreur lors de la récupération de la configuration Stripe:', error));
