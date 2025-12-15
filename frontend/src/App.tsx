import React, {useState} from 'react'
import axios from 'axios'

const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export default function App(){
  const [username, setUsername] = useState('')
  const [message, setMessage] = useState('')

  const createUser = async ()=>{
    try{
      const res = await axios.post(`${API}/auth/register`, {username})
      setMessage(`Created user ${res.data.username}`)
    }catch(e:any){
      setMessage(e?.response?.data?.detail || String(e))
    }
  }

  return (
    <div style={{padding:20,fontFamily:'Arial'}}>
      <h1>RL Mastery - Frontend (Dev)</h1>
      <div>
        <input value={username} onChange={e=>setUsername(e.target.value)} placeholder="username" />
        <button onClick={createUser}>Create User</button>
      </div>
      <div style={{marginTop:20}}>
        <button onClick={async ()=>{
          try{
            const r = await axios.get(`${API}/health`)
            setMessage(JSON.stringify(r.data))
          }catch(e:any){ setMessage(String(e)) }
        }}>Ping Backend</button>
      </div>
      <div style={{marginTop:20}}> {message}</div>

      <hr />
      <p>Example usage:
        - Run backend (uvicorn app.main:app)
        - Run frontend (npm install && npm run dev)
      </p>
    </div>
  )
}
