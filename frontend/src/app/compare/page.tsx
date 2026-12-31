'use client'

import { Fragment, Suspense, useEffect, useState } from 'react'
import { useSearchParams } from 'next/navigation'
import { compareMaterials, MaterialDetail } from '@/lib/api'
import Link from 'next/link'

const ROWS: { label: string; key: keyof MaterialDetail; unit?: string }[] = [
  { label: 'Type', key: 'family' },
  { label: 'Category', key: 'category' },
  { label: 'Tg (°C)', key: 'glass_transition_temp', unit: '°C' },
  { label: 'Tm (°C)', key: 'melting_temp', unit: '°C' },
  { label: 'Max Service Temp', key: 'max_service_temp', unit: '°C' },
  { label: 'Min Service Temp', key: 'min_service_temp', unit: '°C' },
  { label: 'Thermal Conductivity', key: 'thermal_conductivity', unit: 'W/m·K' },
  { label: 'Thermal Expansion', key: 'thermal_expansion', unit: 'µm/m·K' },
  { label: 'Tensile Strength', key: 'tensile_strength', unit: 'MPa' },
  { label: 'Yield Strength', key: 'yield_strength', unit: 'MPa' },
  { label: 'Flexural Strength', key: 'flexural_strength', unit: 'MPa' },
  { label: 'Compressive Strength', key: 'compressive_strength', unit: 'MPa' },
  { label: 'Elongation at Break', key: 'elongation_at_break', unit: '%' },
  { label: "Young's Modulus", key: 'youngs_modulus', unit: 'GPa' },
  { label: 'Hardness', key: 'hardness_vickers', unit: 'HV' },
  { label: 'Fracture Toughness', key: 'fracture_toughness', unit: 'MPa·m½' },
  { label: 'Density', key: 'density', unit: 'g/cm³' },
  { label: 'Water Absorption', key: 'water_absorption', unit: '%' },
  { label: 'Chemical Resistance', key: 'chemical_resistance' },
  { label: 'UV Resistance', key: 'uv_resistance' },
  { label: 'Flame Retardancy', key: 'flame_retardancy' },
  { label: 'Transparency', key: 'transparency' },
  { label: 'Trade Names', key: 'trade_names' },
  { label: 'Manufacturers', key: 'manufacturers' },
]

function CompareContent() {
  const params = useSearchParams()
  const ids = (params.get('ids') || '').split(',').map(Number).filter(Boolean)
  const [materials, setMaterials] = useState<MaterialDetail[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (ids.length) {
      compareMaterials(ids).then(setMaterials).finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  if (loading) return <div className="animate-pulse h-96 bg-gray-200 rounded-xl" />
  if (!ids.length) return (
    <div className="text-center mt-20">
      <p className="text-gray-500 mb-4">No materials selected for comparison.</p>
      <Link href="/" className="text-brand-600 hover:underline">Go to search</Link>
    </div>
  )

  return (
    <div>
      <Link href="/" className="text-sm text-brand-600 hover:underline mb-4 inline-block">← Back to search</Link>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Compare Materials</h1>

      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-x-auto">
        {/* On phones each property name sits on its own line above the values, so three materials fit. */}
        <table className="w-full table-fixed text-xs sm:table-auto sm:text-sm">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              <th className="hidden sm:table-cell text-left py-3 px-4 text-gray-500 font-medium w-48">Property</th>
              {materials.map(m => (
                <th key={m.id} className="text-left align-top sm:align-middle py-3 px-3 sm:px-4 text-gray-900 font-semibold break-words sm:break-normal">
                  <Link href={`/materials/${m.id}`} className="hover:text-brand-600">
                    {m.name}
                  </Link>
                  {m.abbreviation && (
                    <span className="block sm:inline sm:ml-2 text-xs font-mono text-gray-400">{m.abbreviation}</span>
                  )}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {ROWS.map(row => (
              <Fragment key={row.key}>
              <tr className="sm:hidden border-t border-gray-100">
                <th colSpan={materials.length} className="pt-2.5 px-3 text-left font-medium text-gray-500">{row.label}</th>
              </tr>
              <tr className="sm:border-t border-gray-100 sm:hover:bg-gray-50">
                <td className="hidden sm:table-cell py-2.5 px-4 text-gray-500">{row.label}</td>
                {materials.map(m => {
                  const val = m[row.key]
                  return (
                    <td key={m.id} className={`align-top sm:align-middle pt-0.5 pb-2.5 px-3 sm:py-2.5 sm:px-4 break-words sm:break-normal text-gray-900 ${typeof val === 'string' ? 'capitalize' : ''}`}>
                      {val !== null && val !== undefined ? `${val}${row.unit && typeof val === 'number' ? ` ${row.unit}` : ''}` : '—'}
                    </td>
                  )
                })}
              </tr>
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default function ComparePage() {
  return (
    <Suspense fallback={<div className="animate-pulse h-96 bg-gray-200 rounded-xl" />}>
      <CompareContent />
    </Suspense>
  )
}
