import Card from '../components/common/Card'
import Button from '../components/common/Button'

export default function Home() {
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center">
      <h1 className="text-4xl font-bold text-blue-600 mb-6">Welcome to ALX Listing App</h1>
      <Card title="Sample Property" description="A beautiful home listed for demonstration." />
      <Button label="Explore Listings" />
    </div>
  )
}
