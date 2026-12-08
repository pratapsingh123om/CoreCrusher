import { flexRender, getCoreRowModel, getSortedRowModel, useReactTable, type ColumnDef, type SortingState } from '@tanstack/react-table'
import { ArrowUpDown, Search } from 'lucide-react'
import { useMemo, useState } from 'react'

export function DataTable<T>({ data, columns, searchKey }: {data:T[]; columns:ColumnDef<T>[]; searchKey?: keyof T}) {
  const [sorting, setSorting] = useState<SortingState>([]); const [query, setQuery] = useState('')
  const filtered = useMemo(() => !query || !searchKey ? data : data.filter(row => String(row[searchKey] ?? '').toLowerCase().includes(query.toLowerCase())), [data, query, searchKey])
  const table = useReactTable({ data:filtered, columns, state:{sorting}, onSortingChange:setSorting, getCoreRowModel:getCoreRowModel(), getSortedRowModel:getSortedRowModel() })
  return <div className="table-shell">
    {searchKey && <label className="search"><Search size={15}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search records…" /></label>}
    <div className="table-scroll"><table><thead>{table.getHeaderGroups().map(group=><tr key={group.id}>{group.headers.map(header=><th key={header.id}><button onClick={header.column.getToggleSortingHandler()}>{flexRender(header.column.columnDef.header, header.getContext())}{header.column.getCanSort()&&<ArrowUpDown size={12}/>}</button></th>)}</tr>)}</thead>
      <tbody>{table.getRowModel().rows.map(row=><tr key={row.id}>{row.getVisibleCells().map(cell=><td key={cell.id}>{flexRender(cell.column.columnDef.cell, cell.getContext())}</td>)}</tr>)}</tbody></table></div>
  </div>
}

