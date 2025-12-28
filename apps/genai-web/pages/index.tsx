import { useState } from 'react';
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export default function Home() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/query`, {
        query,
        top_k: 5
      });
      setResults(response.data.results);
    } catch (error) {
      console.error('Error searching:', error);
      alert('Error searching documents');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '2rem', maxWidth: '1200px', margin: '0 auto' }}>
      <h1>GenAI Document Search</h1>
      <form onSubmit={handleSearch} style={{ marginBottom: '2rem' }}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter your search query..."
          style={{
            width: '70%',
            padding: '0.5rem',
            fontSize: '1rem',
            marginRight: '1rem'
          }}
        />
        <button
          type="submit"
          disabled={loading}
          style={{
            padding: '0.5rem 1rem',
            fontSize: '1rem',
            backgroundColor: '#0070f3',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: loading ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? 'Searching...' : 'Search'}
        </button>
      </form>

      <div>
        <h2>Results</h2>
        {results.length === 0 ? (
          <p>No results found. Try searching for something.</p>
        ) : (
          results.map((result: any, index: number) => (
            <div
              key={index}
              style={{
                border: '1px solid #ddd',
                borderRadius: '4px',
                padding: '1rem',
                marginBottom: '1rem'
              }}
            >
              <p><strong>Score:</strong> {result.score.toFixed(4)}</p>
              <p>{result.content}</p>
              {result.metadata && Object.keys(result.metadata).length > 0 && (
                <p><strong>Metadata:</strong> {JSON.stringify(result.metadata)}</p>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

