import React, {useState} from 'react'
import axios from 'axios'


export default function UploadForm(){
const [file, setFile] = useState(null)
const [supplier, setSupplier] = useState('')
const [preview, setPreview] = useState(null)


const submit = async e => {
e.preventDefault()
const fd = new FormData()
fd.append('file', file)
fd.append('supplier_name', supplier)
const res = await axios.post('/upload/', fd)
setPreview(res.data)
}


return (
<div>
<form onSubmit={submit}>
<input type="text" placeholder="Supplier name" value={supplier} onChange={e=>setSupplier(e.target.value)} />
<input type="file" accept=".csv" onChange={e=>setFile(e.target.files[0])} />
<button>Upload</button>
</form>


{preview && (
<div>
<h4>Suggestions</h4>
<pre>{JSON.stringify(preview.suggestions, null, 2)}</pre>
<h4>Preview</h4>
<pre>{JSON.stringify(preview.preview, null, 2)}</pre>
</div>
)}
</div>
)
}