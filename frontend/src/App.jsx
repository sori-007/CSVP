import React from 'react'
import UploadForm from './components/UploadForm'
import RulesAdmin from './components/RulesAdmin'


export default function App(){
return (
<div style={{padding:20}}>
<h2>Commission CSV Processor</h2>
<UploadForm />
<hr />
<RulesAdmin />
</div>
)
}