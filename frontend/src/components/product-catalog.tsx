'use client';
import {useMemo, useState} from 'react';
import Link from 'next/link';
import {Grid2X2, List, Search, Eye, Pencil, Power, Package} from 'lucide-react';
type Product={id:string;sku?:string|null;name:string;category?:string|null;subcategory?:string|null;price:number|string;image_url?:string|null;active:boolean;short_description?:string;margin_percentage?:number|null};
type Props={rows:Product[];loading:boolean;error:string;onCreate:()=>void;onEdit:(row:Product)=>void;onDeactivate:(row:Product)=>void};
const money=(value:number|string)=>new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'}).format(Number(value||0));
export default function ProductCatalog({rows,loading,error,onCreate,onEdit,onDeactivate}:Props){
 const [view,setView]=useState<'cards'|'table'>('cards'),[search,setSearch]=useState(''),[category,setCategory]=useState(''),[status,setStatus]=useState(''),[page,setPage]=useState(1),pageSize=12;
 const categories=useMemo(()=>Array.from(new Set(rows.map(row=>row.category).filter((value):value is string=>Boolean(value)))).sort((a,b)=>a.localeCompare(b,'pt-BR')),[rows]);
 const filtered=useMemo(()=>rows.filter(row=>{const term=search.trim().toLocaleLowerCase('pt-BR');const matches=!term||row.name.toLocaleLowerCase('pt-BR').includes(term)||String(row.sku||'').toLocaleLowerCase('pt-BR').includes(term);return matches&&(!category||row.category===category)&&(!status||(status==='active'?row.active:!row.active))}),[rows,search,category,status]);
 const pages=Math.max(1,Math.ceil(filtered.length/pageSize)),currentPage=Math.min(page,pages),visible=filtered.slice((currentPage-1)*pageSize,currentPage*pageSize);
 const reset=(fn:()=>void)=>{fn();setPage(1)};
 return <section className="product-catalog" aria-label="Catálogo de produtos">
  <div className="catalog-toolbar"><label className="catalog-search"><Search size={16}/><input aria-label="Pesquisar por nome ou SKU" placeholder="Pesquisar produto ou SKU" value={search} onChange={e=>reset(()=>setSearch(e.target.value))}/></label>
   <label className="catalog-filter">Categoria<select aria-label="Filtrar categoria" value={category} onChange={e=>reset(()=>setCategory(e.target.value))}><option value="">Todas</option>{categories.map(item=><option key={item} value={item}>{item}</option>)}</select></label>
   <label className="catalog-filter">Situação<select aria-label="Filtrar situação" value={status} onChange={e=>reset(()=>setStatus(e.target.value))}><option value="">Todas</option><option value="active">Ativos</option><option value="inactive">Inativos</option></select></label>
   <div className="view-switch" role="group" aria-label="Modo de visualização"><button className={view==='cards'?'selected':''} aria-label="Visualização em cards" aria-pressed={view==='cards'} onClick={()=>setView('cards')}><Grid2X2 size={17}/></button><button className={view==='table'?'selected':''} aria-label="Visualização em tabela" aria-pressed={view==='table'} onClick={()=>setView('table')}><List size={17}/></button></div>
  </div>
  {error&&<p className="error" role="alert">{error}</p>}
  {loading?<div className="empty" role="status">Carregando produtos…</div>:visible.length===0?<div className="empty"><Package size={24}/><p>{rows.length===0?'Ainda não há produtos cadastrados.':'Nenhum produto corresponde aos filtros.'}</p><button className="btn" onClick={onCreate}>{rows.length===0?'Adicionar primeiro produto':'Cadastrar produto'}</button></div>:
   view==='cards'?<div className="product-grid">{visible.map(product=><article className="product-card" key={product.id}>
    <Link className="product-image" href={'/products/'+product.id} aria-label={'Visualizar '+product.name}>{product.image_url?<img src={product.image_url} alt={product.name}/>:<Package size={32}/>}</Link>
    <div className="product-card-body"><div className="product-card-top"><span className={'status-pill '+(product.active?'active':'inactive')}>{product.active?'Ativo':'Inativo'}</span><span className="product-category">{product.category||'Sem categoria'}</span></div>
     <h2>{product.name}</h2><div className="product-sku">{product.sku?'SKU '+product.sku:'SKU não informado'}</div><p className="product-description">{product.short_description||'Sem descrição resumida.'}</p>
     <div className="product-price">{money(product.price)}</div>{product.margin_percentage!==null&&product.margin_percentage!==undefined&&<div className="product-margin">Margem calculada: {product.margin_percentage}%</div>}
     <div className="product-actions"><Link className="btn secondary" href={'/products/'+product.id}><Eye size={14}/>Ver</Link><button className="btn secondary" onClick={()=>onEdit(product)}><Pencil size={14}/>Editar</button>{product.active&&<button className="btn secondary" onClick={()=>onDeactivate(product)}><Power size={14}/>Desativar</button>}</div>
    </div></article>)}</div>:
   <div className="product-table-wrap"><table className="table product-table"><thead><tr><th>Produto</th><th>SKU</th><th>Categoria</th><th>Preço</th><th>Situação</th><th>Ações</th></tr></thead><tbody>{visible.map(product=><tr key={product.id}><td><Link className="product-table-name" href={'/products/'+product.id}>{product.image_url?<img src={product.image_url} alt=""/>:<Package size={18}/>}<span>{product.name}</span></Link></td><td>{product.sku||'—'}</td><td>{product.category||'—'}</td><td>{money(product.price)}</td><td><span className={'status-pill '+(product.active?'active':'inactive')}>{product.active?'Ativo':'Inativo'}</span></td><td><div className="product-actions"><Link className="btn secondary" href={'/products/'+product.id} aria-label="Visualizar"><Eye size={14}/></Link><button className="btn secondary" aria-label="Editar" onClick={()=>onEdit(product)}><Pencil size={14}/></button>{product.active&&<button className="btn secondary" aria-label="Desativar" onClick={()=>onDeactivate(product)}><Power size={14}/></button>}</div></td></tr>)}</tbody></table></div>}
  {filtered.length>0&&<div className="catalog-pagination"><span>{filtered.length} produto(s) · Página {currentPage} de {pages}</span><div><button className="btn secondary" disabled={currentPage<=1} onClick={()=>setPage(currentPage-1)}>Anterior</button><button className="btn secondary" disabled={currentPage>=pages} onClick={()=>setPage(currentPage+1)}>Próxima</button></div></div>}
 </section>
}
