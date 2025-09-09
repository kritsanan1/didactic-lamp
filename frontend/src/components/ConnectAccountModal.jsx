import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { 
  Facebook, 
  Twitter, 
  Instagram, 
  Linkedin, 
  MessageSquare,
  X,
  Loader2
} from 'lucide-react'

const platforms = [
  {
    id: 'facebook',
    name: 'Facebook',
    icon: Facebook,
    color: 'bg-blue-500 hover:bg-blue-600',
    description: 'Connect your Facebook page or profile'
  },
  {
    id: 'twitter',
    name: 'Twitter',
    icon: Twitter,
    color: 'bg-sky-500 hover:bg-sky-600',
    description: 'Connect your Twitter account'
  },
  {
    id: 'instagram',
    name: 'Instagram',
    icon: Instagram,
    color: 'bg-pink-500 hover:bg-pink-600',
    description: 'Connect your Instagram business account'
  },
  {
    id: 'linkedin',
    name: 'LinkedIn',
    icon: Linkedin,
    color: 'bg-blue-700 hover:bg-blue-800',
    description: 'Connect your LinkedIn profile or page'
  },
  {
    id: 'tiktok',
    name: 'TikTok',
    icon: MessageSquare,
    color: 'bg-black hover:bg-gray-800',
    description: 'Connect your TikTok account'
  }
]

export default function ConnectAccountModal({ onClose, onAccountConnected }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [connectingPlatform, setConnectingPlatform] = useState(null)

  const handleConnectPlatform = async (platform) => {
    setLoading(true)
    setError('')
    setConnectingPlatform(platform.id)

    try {
      // Get authorization URL from backend
      const response = await fetch(`/api/auth/${platform.id}`)
      const data = await response.json()

      if (response.ok && data.auth_url) {
        // Open OAuth URL in new window
        const authWindow = window.open(
          data.auth_url,
          'oauth',
          'width=600,height=600,scrollbars=yes,resizable=yes'
        )

        // Listen for OAuth completion
        const checkClosed = setInterval(() => {
          if (authWindow.closed) {
            clearInterval(checkClosed)
            // Simulate successful connection for demo
            setTimeout(() => {
              const mockAccount = {
                id: `${platform.id}_demo_user`,
                platform: platform.id,
                username: `Demo ${platform.name} User`,
                connected_at: new Date().toISOString(),
                status: 'active'
              }
              onAccountConnected(mockAccount)
              setLoading(false)
              setConnectingPlatform(null)
            }, 1000)
          }
        }, 1000)

        // Timeout after 5 minutes
        setTimeout(() => {
          if (!authWindow.closed) {
            authWindow.close()
            clearInterval(checkClosed)
            setError('OAuth timeout. Please try again.')
            setLoading(false)
            setConnectingPlatform(null)
          }
        }, 300000)
      } else {
        setError(data.error || 'Failed to get authorization URL')
        setLoading(false)
        setConnectingPlatform(null)
      }
    } catch (err) {
      setError('Network error. Please try again.')
      setLoading(false)
      setConnectingPlatform(null)
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <Card className="w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle>Connect Social Media Account</CardTitle>
              <CardDescription>
                Choose a platform to connect to your account
              </CardDescription>
            </div>
            <Button variant="ghost" size="sm" onClick={onClose}>
              <X className="h-4 w-4" />
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {error && (
            <Alert variant="destructive" className="mb-6">
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {platforms.map((platform) => {
              const IconComponent = platform.icon
              const isConnecting = connectingPlatform === platform.id
              
              return (
                <Button
                  key={platform.id}
                  variant="outline"
                  className={`h-auto p-4 flex flex-col items-center space-y-2 ${
                    isConnecting ? 'opacity-50 cursor-not-allowed' : ''
                  }`}
                  onClick={() => handleConnectPlatform(platform)}
                  disabled={loading}
                >
                  <div className={`p-3 rounded-full ${platform.color} text-white`}>
                    {isConnecting ? (
                      <Loader2 className="h-6 w-6 animate-spin" />
                    ) : (
                      <IconComponent className="h-6 w-6" />
                    )}
                  </div>
                  <div className="text-center">
                    <h3 className="font-medium">{platform.name}</h3>
                    <p className="text-xs text-muted-foreground mt-1">
                      {isConnecting ? 'Connecting...' : platform.description}
                    </p>
                  </div>
                </Button>
              )
            })}
          </div>

          <div className="mt-6 p-4 bg-muted rounded-lg">
            <h4 className="font-medium mb-2">Demo Mode</h4>
            <p className="text-sm text-muted-foreground">
              This is a demonstration of the social media integration system. 
              In a production environment, clicking a platform would redirect you to 
              the actual OAuth authorization page for that platform.
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

