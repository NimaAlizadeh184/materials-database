'use client'

import { useState, useEffect, useCallback } from 'react'
import { SlidersHorizontal } from 'lucide-react'
import { fetchMaterials, MaterialListItem, FilterParams } from '@/lib/api'
import FilterSidebar from '@/components/FilterSidebar'
import MaterialCard from '@/components/MaterialCard'
import SearchBar from '@/components/SearchBar'

export default function HomePage() {
  const [materials, setMaterials] = useState<MaterialListItem[]>([])
  const [filters, setFilters] = useState<FilterParams>({})
  const [loading, setLoading] = useState(true)
  const [compareIds, setCompareIds] = useState<number[]>([])
  const [filtersOpen, setFiltersOpen] = useState(false) // small screens only; always shown on desktop

  const load = useCallback(async (params: FilterParams) => {
    setLoading(true)
    try {
      const data = await fetchMaterials(params)
      setMaterials(data)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load(filters) }, [filters, load])

  const toggleCompare = (id: number) => {
    setCompareIds(prev =>
      prev.includes(id) ? prev.filter(i => i !== id) : prev.length < 3 ? [...prev, id] : prev
    )
  }

  const activeFilters = Object.entries(filters).filter(([key, value]) => key !== 'search' && value !== undefined).length

  return (
    <div className="flex flex-col gap-4 lg:flex-row lg:gap-8">
      <aside className="lg:w-64 lg:shrink-0">
        <button
          onClick={() => setFiltersOpen(open => !open)}
          aria-expanded={filtersOpen}
          aria-controls="filters"
          className="lg:hidden w-full flex items-center justify-center gap-2 bg-white border border-gray-300 rounded-xl px-4 py-2.5 text-sm font-medium text-gray-700"
        >
          <SlidersHorizontal className="w-4 h-4" />
          {filtersOpen ? 'Hide filters' : 'Show filters'}{activeFilters > 0 && ` (${activeFilters} on)`}
        </button>
        <div id="filters" className={`${filtersOpen ? 'mt-3' : 'hidden'} lg:mt-0 lg:block`}>
          <FilterSidebar filters={filters} onChange={setFilters} />
        </div>
      </aside>

      <div className="flex-1 min-w-0">
        <div className="mb-4 lg:mb-6">
          <SearchBar
            value={filters.search || ''}
            onChange={search => setFilters(f => ({ ...f, search }))}
          />
        </div>

        {compareIds.length > 0 && (
          <div className="mb-4 flex flex-wrap items-center gap-3 bg-brand-50 border border-brand-200 rounded-lg px-4 py-3">
            <span className="text-sm font-medium text-brand-700">
              {compareIds.length} material{compareIds.length > 1 ? 's' : ''} selected for comparison
            </span>
            <a
              href={`/compare?ids=${compareIds.join(',')}`}
              className="ml-auto bg-brand-600 text-white text-sm px-4 py-1.5 rounded-md hover:bg-brand-700 transition-colors"
            >
              Compare
            </a>
            <button
              onClick={() => setCompareIds([])}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              Clear
            </button>
          </div>
        )}

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="h-48 bg-gray-200 rounded-xl animate-pulse" />
            ))}
          </div>
        ) : materials.length === 0 ? (
          <p className="text-center text-gray-500 mt-20">No materials found. Try adjusting your filters.</p>
        ) : (
          <>
            <p className="text-sm text-gray-500 mb-4">{materials.length} materials found</p>
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {materials.map(m => (
                <MaterialCard
                  key={m.id}
                  material={m}
                  selected={compareIds.includes(m.id)}
                  onToggleCompare={toggleCompare}
                />
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
