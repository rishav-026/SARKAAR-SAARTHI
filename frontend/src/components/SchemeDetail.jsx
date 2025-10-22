import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';
import LoadingSpinner from './LoadingSpinner';

function SchemeDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [scheme, setScheme] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchScheme = async () => {
      try {
        const response = await api.get(`/schemes/${id}`);
        setScheme(response.data);
      } catch (error) {
        console.error('Failed to fetch scheme:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchScheme();
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-screen">
        <LoadingSpinner />
      </div>
    );
  }

  if (!scheme) {
    return (
      <div className="max-w-4xl mx-auto p-8 text-center">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Scheme not found</h2>
        <button
          onClick={() => navigate('/')}
          className="btn btn-primary bg-blue-600 hover:bg-blue-700 text-white py-2 px-6 rounded-lg"
        >
          Go Home
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto p-8">
      <button
        onClick={() => navigate('/')}
        className="mb-4 text-blue-600 hover:text-blue-800 flex items-center gap-2"
      >
        ← Back to Home
      </button>

      <div className="bg-white rounded-lg shadow-lg p-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">{scheme.title}</h1>

        <div className="flex gap-2 mb-6 flex-wrap">
          <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
            {scheme.category}
          </span>
          <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-medium">
            {scheme.state}
          </span>
        </div>

        <Section title="Description">
          <p className="text-gray-700 leading-relaxed">{scheme.description}</p>
        </Section>

        <Section title="Eligibility">
          <p className="text-gray-700 leading-relaxed">{scheme.eligibility}</p>
        </Section>

        <Section title="Benefits">
          <p className="text-gray-700 leading-relaxed">{scheme.benefits}</p>
        </Section>

        <Section title="How to Apply">
          <p className="text-gray-700 leading-relaxed">{scheme.how_to_apply}</p>
        </Section>

        {scheme.required_documents && scheme.required_documents.length > 0 && (
          <Section title="Required Documents">
            <ul className="list-disc list-inside space-y-1 text-gray-700">
              {scheme.required_documents.map((doc, idx) => (
                <li key={idx}>{doc}</li>
              ))}
            </ul>
          </Section>
        )}

        {scheme.source_url && (
          <div className="mt-8">
            <a
              href={scheme.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-block bg-green-600 hover:bg-green-700 text-white font-medium py-3 px-6 rounded-lg transition"
            >
              Visit Official Website →
            </a>
          </div>
        )}
      </div>
    </div>
  );
}

function Section({ title, children }) {
  return (
    <div className="mb-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-2 border-b pb-2">{title}</h2>
      {children}
    </div>
  );
}

export default SchemeDetail;
