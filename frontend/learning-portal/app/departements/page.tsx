"use client";

import { useEffect, useState } from "react";

interface Departement {
  id: number;
  nom: string;
}

export default function DepartementsPage() {
  const [departements, setDepartements] = useState<Departement[]>([]);
  const [loading, setLoading] = useState(true);
  const [newNom, setNewNom] = useState("");
  const [showForm, setShowForm] = useState(false);

  useEffect(() => {
    // Fonction async définie à l'intérieur de l'effet
    const fetchDepartements = async () => {
      try {
        const res = await fetch("http://localhost:8080/api/departements");
        if (res.ok) {
          const data = await res.json();
          setDepartements(data);
        }
      } catch (error) {
        console.error("Erreur chargement départements:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchDepartements();
  }, []); // Dépendance vide = exécuté une seule fois

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newNom.trim()) return;
    
    try {
      const res = await fetch("http://localhost:8080/api/departements", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ nom: newNom }),
      });
      if (res.ok) {
        setNewNom("");
        setShowForm(false);
        // Recharger la liste après ajout
        const refreshRes = await fetch("http://localhost:8080/api/departements");
        if (refreshRes.ok) {
          const data = await refreshRes.json();
          setDepartements(data);
        }
        alert("✅ Département ajouté avec succès !");
      }
    } catch (error) {
      console.error("Erreur:", error);
      alert("❌ Erreur de connexion");
    }
  };

  const handleDelete = async (id: number) => {
    if (confirm("⚠️ Supprimer ce département ?")) {
      try {
        const res = await fetch(`http://localhost:8080/api/departements/${id}`, { 
          method: "DELETE" 
        });
        if (res.ok) {
          // Recharger la liste après suppression
          const refreshRes = await fetch("http://localhost:8080/api/departements");
          if (refreshRes.ok) {
            const data = await refreshRes.json();
            setDepartements(data);
          }
          alert("✅ Département supprimé");
        }
      } catch (error) {
        console.error("Erreur:", error);
        alert("❌ Erreur de connexion");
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
        <h1 className="text-2xl font-bold">🏫 Gestion des départements</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition"
        >
          {showForm ? "❌ Annuler" : "+ Ajouter un département"}
        </button>
      </div>

      {showForm && (
        <div className="bg-white rounded-lg shadow-md p-6 mb-6 border border-gray-200">
          <form onSubmit={handleSubmit} className="flex gap-4">
            <input
              type="text"
              placeholder="Nom du département (ex: Informatique)"
              className="flex-1 p-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-400"
              value={newNom}
              onChange={(e) => setNewNom(e.target.value)}
              required
            />
            <button type="submit" className="bg-green-600 text-white px-6 py-2 rounded-lg hover:bg-green-700 transition">
              💾 Créer
            </button>
          </form>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {departements.length === 0 ? (
          <div className="text-center py-12 text-gray-500 col-span-full">
            Aucun département
          </div>
        ) : (
          departements.map((departement) => (
            <div 
              key={departement.id} 
              className="bg-white rounded-lg shadow-md p-4 flex justify-between items-center hover:shadow-lg transition"
            >
              <span className="text-lg text-gray-800">🏫 {departement.nom}</span>
              <button
                onClick={() => handleDelete(departement.id)}
                className="bg-red-500 text-white px-3 py-1 rounded hover:bg-red-600 transition"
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
