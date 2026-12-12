export default function DataTable({ label, columns, children }) {
  return (
    <div className="max-w-full overflow-x-auto rounded-xl focus-visible:outline" role="region" aria-label={label} tabIndex={0}>
      <table className="w-full text-left text-sm [&_td]:p-2.5">
        <caption className="sr-only">{label}</caption>
        <thead className="border-b border-line text-xs uppercase text-muted">
          <tr>
            {columns.map((column) => <th key={column} scope="col" className="p-2.5">{column}</th>)}
          </tr>
        </thead>
        <tbody className="divide-y divide-line">{children}</tbody>
      </table>
    </div>
  );
}
