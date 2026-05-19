"use client";

import { useEffect, useState } from "react";

interface Etudiant {
  id: number;
  cin: string;
  nom: string;
  email: string;
  dateNaissance: string;
  anneePremiereInscription: number;
  age: number;
  departementNom?: string;
}

interface Departement {
  id: number;
  nom: string;
}

export default function EtudiantsPage() {
  const [etudiants, setEtudiants] = useState<Etudiant[]>([]);
  const [departements, setDepartements] = useState<Departement[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    cin: "",
    nom: "",
    email: "",
    dateNaissance: "",
    anneePremiereInscription: new Date().getFullYear(),
    departementId: "",
  });

  // Charger les étudiants
  const loadEtudiants = () => {
    fetch("http://localhost:8080/api/etudiants")
      .then((res) => res.json())
      .then((data) => {
        setEtudiants(data);
      })
      .catch((error) => {
        console.error("Erreur chargement étudiants:", error);
      });
  };

  // Charger les départements
  const loadDepartements = () => {
    fetch("http://localhost:8080/api/departements")
      .then((res) => res.json())
      .then((data) => {
        setDepartements(data);
      })
      .catch((error) => {
        console.error("Erreur chargement départements:", error);
      })
      .finally(() => {
        setLoading(false);
      });
  };

  useEffect(() => {
    loadEtudiants();
    loadDepartements();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const payload = {
        cin: formData.cin,
        nom: formData.nom,
        email: formData.email,
        dateNaissance: formData.dateNaissance,
        anneePremiereInscription: parseInt(formData.anneePremiereInscription.toString()),
        departementId: formData.departementId ? parseInt(formData.departementId) : null,
      };
      
      const res = await fetch("http://localhost:8080/api/etudiants", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      
      if (res.ok) {
        setShowForm(false);
        setFormData({
          cin: "",
          nom: "",
          email: "",
          dateNaissance: "",
          anneePremiereInscription: new Date().getFullYear(),
          departementId: "",
        });
        loadEtudiants();
        alert("✅ Étudiant ajouté avec succès !");
      } else {
        alert("❌ Erreur lors de l'ajout");
      }
    } catch (error) {
      console.error("Erreur:", error);
      alert("❌ Erreur de connexion au serveur");
    }
  };

  const handleDelete = async (id: number) => {
    if (confirm("⚠️ Supprimer cet étudiant ?")) {
      try {
        const res = await fetch(`http://localhost:8080/api/etudiants/${id}`, { 
          method: "DELETE" 
        });
        if (res.ok) {
          loadEtudiants();
          alert("✅ Étudiant supprimé");
        }
      } catch (error) {
        console.error("Erreur:", error);
      }
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-xl text-gray-600">Chargement...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">📋 Liste des étudiants</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition"
        >
          {showForm ? "❌ Annuler" : "+ Ajouter un étudiant"}
        </button>
      </div>

      {showForm && (
        <div className="bg-white rounded-lg shadow-md p-6 mb-6 border border-gray-200">
          <h2 className="text-xl font-semibold mb-4 text-gray-800">Nouvel étudiant</h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input
              type="text"
              placeholder="CIN *"
              className="p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
              value={formData.cin}
              onChange={(e) => setFormData({ ...formData, cin: e.target.value })}
              required
            />
            <input
              type="text"
              placeholder="Nom complet *"
              className="p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
              value={formData.nom}
              onChange={(e) => setFormData({ ...formData, nom: e.target.value })}
              required
            />
            <input
              type="email"
              placeholder="Email *"
              className="p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              required
            />
            <input
              type="date"
              className="p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
              value={formData.dateNaissance}
              onChange={(e) => setFormData({ ...formData, dateNaissance: e.target.value })}
              required
            />
            <input
              type="number"
              placeholder="Année d'inscription"
              className="p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
              value={formData.anneePremiereInscription}
              onChange={(e) => setFormData({ ...formData, anneePremiereInscription: parseInt(e.target.value) })}
            />
            <select
              className="p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
              value={formData.departementId}
              onChange={(e) => setFormData({ ...formData, departementId: e.target.value })}
            >
              <option value="">Sélectionner un département</option>
              {departements.map((dep) => (
                <option key={dep.id} value={dep.id}>{dep.nom}</option>
              ))}
            </select>
            <button type="submit" className="bg-green-600 text-white p-2 rounded-lg hover:bg-green-700 transition md:col-span-2">
              💾 Enregistrer étudiant
            </button>
          </form>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4">
        {etudiants.length === 0 ? (
          <div className="text-center py-12 text-gray-500">Aucun étudiant trouvé</div>
        ) : (
          etudiants.map((etudiant) => (
            <div key={etudiant.id} className="bg-white rounded-lg shadow-md p-4 flex justify-between items-center hover:shadow-lg transition">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-gray-800">{etudiant.nom}</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2 text-sm text-gray-600">
                  <p>📇 CIN: {etudiant.cin}</p>
                  <p>📧 {etudiant.email}</p>
                  <p>🎂 {etudiant.age} ans</p>
                  <p>📅 {etudiant.anneePremiereInscription}</p>
                </div>
                {etudiant.departementNom && (
                  <p className="text-blue-600 text-sm mt-1">🏫 {etudiant.departementNom}</p>
                )}
              </div>
              <button
                onClick={() => handleDelete(etudiant.id)}
                className="bg-red-500 text-white px-3 py-1 rounded hover:bg-red-600 transition ml-4"
              >
                🗑️ Supprimer
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
