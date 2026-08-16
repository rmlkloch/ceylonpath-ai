import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:http/http.dart' as http;
import 'package:audioplayers/audioplayers.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:geolocator/geolocator.dart';
import 'dart:convert';
import 'dart:io';

void main() {
  runApp(
    ChangeNotifierProvider(
      create: (context) => AppState(),
      child: const CeylonPathApp(),
    ),
  );
}

String get apiBaseUrl {
  if (kIsWeb) return 'http://127.0.0.1:8000/api/v1';
  if (Platform.isAndroid) return 'http://10.0.2.2:8000/api/v1';
  return 'http://127.0.0.1:8000/api/v1';
}

class User {
  final String name;
  final List<String> preferences;
  
  User({required this.name, required this.preferences});
}

class AppState extends ChangeNotifier {
  final User user = User(
    name: "Alex", 
    preferences: ["Heritage & Fortresses", "Hidden Gems", "Heritage"]
  );
  
  List<LatLng> activeRoutePolyline = [];
  List<Map<String, dynamic>> activeCorridorGems = [];
  
  void setRoute(List<LatLng> polyline, List<dynamic> gems) {
    activeRoutePolyline = polyline;
    activeCorridorGems = gems.map((gem) => {
      ...gem as Map<String, dynamic>,
      'isVisible': true
    }).toList();
    notifyListeners();
  }
  
  void toggleGemVisibility(int index, bool visible) {
    activeCorridorGems[index]['isVisible'] = visible;
    notifyListeners();
  }
}

class CeylonPathApp extends StatelessWidget {
  const CeylonPathApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'CeylonPath AI',
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF0F5132),
          primary: const Color(0xFF0F5132),
          secondary: const Color(0xFF198754),
          surface: Colors.white,
        ),
        cardTheme: CardThemeData(
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          elevation: 2,
        ),
        appBarTheme: const AppBarTheme(
          centerTitle: true,
          elevation: 0,
          backgroundColor: Color(0xFF0F5132),
          foregroundColor: Colors.white,
        ),
        fontFamily: 'Roboto',
      ),
      home: const MainAppScreen(),
    );
  }
}

class MainAppScreen extends StatefulWidget {
  const MainAppScreen({Key? key}) : super(key: key);

  @override
  State<MainAppScreen> createState() => _MainAppScreenState();
}

class _MainAppScreenState extends State<MainAppScreen> {
  int _currentIndex = 0;
  List<dynamic> _locations = [];

  @override
  void initState() {
    super.initState();
    _fetchLocations();
  }

  Future<void> _fetchLocations() async {
    try {
      final response = await http.get(Uri.parse('$apiBaseUrl/locations/'));
      if (response.statusCode == 200) {
        setState(() {
          _locations = json.decode(response.body);
        });
      }
    } catch (e) {
      // ignore
    }
  }

  void _onDrawerItemTapped(int index) {
    setState(() {
      _currentIndex = index;
    });
    Navigator.pop(context); // Close the drawer
  }

  @override
  Widget build(BuildContext context) {
    // We use an IndexedStack so the state of each screen is preserved!
    return Scaffold(
      appBar: AppBar(
        title: const Text('CeylonPath AI'),
      ),
      drawer: Drawer(
        child: ListView(
          padding: EdgeInsets.zero,
          children: [
            DrawerHeader(
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.primary,
              ),
              child: const Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  Text(
                    'CeylonPath AI',
                    style: TextStyle(color: Colors.white, fontSize: 24, fontWeight: FontWeight.bold),
                  ),
                  SizedBox(height: 8),
                  Text(
                    'Your Intelligent Guide',
                    style: TextStyle(color: Colors.white70, fontSize: 14),
                  ),
                ],
              ),
            ),
            ListTile(
              leading: const Icon(Icons.map),
              title: const Text('Map & Route'),
              selected: _currentIndex == 0,
              onTap: () => _onDrawerItemTapped(0),
            ),
            ListTile(
              leading: const Icon(Icons.headphones),
              title: const Text('Audio Guide'),
              selected: _currentIndex == 1,
              onTap: () => _onDrawerItemTapped(1),
            ),
            ListTile(
              leading: const Icon(Icons.add_location_alt),
              title: const Text('Submit a Gem'),
              selected: _currentIndex == 2,
              onTap: () => _onDrawerItemTapped(2),
            ),
          ],
        ),
      ),
      body: IndexedStack(
        index: _currentIndex,
        children: [
          UnifiedMapRouteScreen(locations: _locations),
          const AudioGuideTab(),
          const SubmitGemTab(),
        ],
      ),
    );
  }
}

// ==========================================
// Screen 1: Unified Map & Route Planner
// ==========================================
class UnifiedMapRouteScreen extends StatefulWidget {
  final List<dynamic> locations;

  const UnifiedMapRouteScreen({
    Key? key,
    required this.locations,
  }) : super(key: key);

  @override
  State<UnifiedMapRouteScreen> createState() => _UnifiedMapRouteScreenState();
}

class _UnifiedMapRouteScreenState extends State<UnifiedMapRouteScreen> {
  // Map Controller
  final MapController _mapController = MapController();
  
  // Route Planner State
  final List<TextEditingController> _waypointControllers = [TextEditingController(), TextEditingController()];
  final List<String> _availableCategories = ['Religious & Cultural', 'Beaches & Coastal', 'Wildlife & Sanctuaries', 'Heritage & Fortresses', 'Nature, Lakes & Peaks', 'Hidden Gems'];
  final List<String> _selectedCategories = [];

  bool _isLoading = false;
  Map<String, dynamic>? _apiResponse;
  String? _errorMsg;
  int _selectedRouteIndex = 0;

  // Draggable Sheet Controller
  final DraggableScrollableController _sheetController = DraggableScrollableController();

  @override
  void dispose() {
    for (var c in _waypointControllers) {
      c.dispose();
    }
    _sheetController.dispose();
    super.dispose();
  }

  void _addWaypoint() {
    setState(() {
      _waypointControllers.insert(_waypointControllers.length - 1, TextEditingController());
    });
  }
  
  void _removeWaypoint(int index) {
    if (_waypointControllers.length > 2) {
      setState(() {
        final c = _waypointControllers.removeAt(index);
        c.dispose();
      });
    }
  }

  Future<void> _generateRoute() async {
    final origin = _waypointControllers.first.text.trim();
    final dest = _waypointControllers.last.text.trim();
    if (origin.isEmpty || dest.isEmpty) return;
    
    final stops = _waypointControllers.sublist(1, _waypointControllers.length - 1)
        .map((c) => c.text.trim())
        .where((text) => text.isNotEmpty)
        .toList();

    setState(() {
      _isLoading = true;
      _apiResponse = null;
      _errorMsg = null;
      _selectedRouteIndex = 0;
    });

    try {
      final queryParams = {
        'origin_name': origin,
        'destination_name': dest,
      };
      
      if (stops.isNotEmpty) {
        queryParams['stops'] = stops.join(',');
      }
      
      if (_selectedCategories.isNotEmpty) {
        queryParams['categories'] = _selectedCategories.join(',');
      }

      final uri = Uri.parse('$apiBaseUrl/routes/').replace(queryParameters: queryParams);

      final response = await http.get(uri);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        setState(() => _apiResponse = data);
        _applyRouteSelection();
        
        // Minimize the sheet slightly so they can see the map
        _sheetController.animateTo(
          0.4, 
          duration: const Duration(milliseconds: 300), 
          curve: Curves.easeInOut
        );

      } else {
        setState(() => _errorMsg = 'Failed to generate route. Error ${response.statusCode}');
      }
    } catch (e) {
      setState(() => _errorMsg = 'Error connecting to routing engine: $e');
    } finally {
      setState(() => _isLoading = false);
    }
  }

  void _applyRouteSelection() {
    if (_apiResponse == null) return;
    final routes = _apiResponse!['routes'] as List;
    if (routes.isEmpty) return;
    
    final route = routes[_selectedRouteIndex];
    final coords = route['geometry']['coordinates'] as List;
    final polyline = coords.map((c) => LatLng(c[1], c[0])).toList();
    final gems = route['corridor_gems'] as List;
    
    context.read<AppState>().setRoute(polyline, gems);

    // Center map on the route
    if (polyline.isNotEmpty) {
      final midIndex = polyline.length ~/ 2;
      _mapController.move(polyline[midIndex], 8.5);
    }
  }

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppState>();
    final activeRoutePolyline = appState.activeRoutePolyline;
    // Only show visible gems
    final visibleCorridorGems = appState.activeCorridorGems.where((g) => g['isVisible'] == true).toList();
    final displayLocations = visibleCorridorGems.isNotEmpty ? visibleCorridorGems : widget.locations;
    
    return Stack(
      children: [
        // 1. Background Map Layer
        FlutterMap(
          mapController: _mapController,
          options: MapOptions(
            initialCenter: const LatLng(7.8731, 80.7718),
            initialZoom: 7.5,
          ),
          children: [
            TileLayer(
              urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
              userAgentPackageName: 'com.ceylonpath.app',
            ),
            if (activeRoutePolyline.isNotEmpty)
              PolylineLayer(
                polylines: [
                  Polyline(
                    points: activeRoutePolyline,
                    strokeWidth: 5.0,
                    color: Colors.blueAccent,
                  ),
                ],
              ),
            MarkerLayer(
              markers: widget.locations.map((loc) {
                final isCorridorGemMatch = appState.activeCorridorGems.firstWhere((g) => g['id'] == loc['id'], orElse: () => {});
                final isCorridorGem = isCorridorGemMatch.isNotEmpty;
                final isVisible = isCorridorGem ? isCorridorGemMatch['isVisible'] == true : true;
                
                // If it's a corridor gem but unchecked, don't show it
                // If we are currently showing a route, we ONLY show visible corridor gems
                if (activeRoutePolyline.isNotEmpty && !isCorridorGem) return null;
                if (!isVisible) return null;

                return Marker(
                  point: LatLng(loc['latitude'] ?? 7.8, loc['longitude'] ?? 80.7),
                  width: 40,
                  height: 40,
                  child: Icon(
                    Icons.location_on, 
                    color: isCorridorGem ? Colors.amber : const Color(0xFF0F5132), 
                    size: isCorridorGem ? 48 : 40
                  ),
                );
              }).whereType<Marker>().toList(),
            ),
          ],
        ),

        // 2. Foreground Draggable Bottom Sheet
        DraggableScrollableSheet(
          controller: _sheetController,
          initialChildSize: 0.4,
          minChildSize: 0.1,
          maxChildSize: 0.9,
          builder: (BuildContext context, ScrollController scrollController) {
            return Container(
              decoration: const BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
                boxShadow: [
                  BoxShadow(color: Colors.black26, blurRadius: 10, spreadRadius: 0)
                ],
              ),
              child: ListView(
                controller: scrollController,
                padding: const EdgeInsets.all(16.0),
                children: [
                  // Drag Handle Indicator
                  Center(
                    child: Container(
                      width: 40,
                      height: 5,
                      margin: const EdgeInsets.only(bottom: 16),
                      decoration: BoxDecoration(
                        color: Colors.grey.shade300,
                        borderRadius: BorderRadius.circular(10),
                      ),
                    ),
                  ),
                  
                  Text(
                    'Plan Your Route', 
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 16),

                  // Route Form
                  Card(
                    color: Colors.grey.shade50,
                    elevation: 0,
                    shape: RoundedRectangleBorder(
                      side: BorderSide(color: Colors.grey.shade200),
                      borderRadius: BorderRadius.circular(12)
                    ),
                    child: Padding(
                      padding: const EdgeInsets.all(16.0),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          ...List.generate(_waypointControllers.length, (index) {
                            bool isOrigin = index == 0;
                            bool isDest = index == _waypointControllers.length - 1;
                            return Padding(
                              padding: const EdgeInsets.only(bottom: 8.0),
                              child: Row(
                                children: [
                                  Expanded(
                                    child: TextField(
                                      controller: _waypointControllers[index],
                                      decoration: InputDecoration(
                                        labelText: isOrigin ? 'Origin' : (isDest ? 'Destination' : 'Stop ${index}'), 
                                        border: const OutlineInputBorder(),
                                        prefixIcon: Icon(isOrigin ? Icons.trip_origin : (isDest ? Icons.flag : Icons.stop_circle)),
                                        isDense: true,
                                      ),
                                    ),
                                  ),
                                  if (!isOrigin && !isDest)
                                    IconButton(
                                      icon: const Icon(Icons.remove_circle, color: Colors.red),
                                      onPressed: () => _removeWaypoint(index),
                                    )
                                ],
                              ),
                            );
                          }),
                          Align(
                            alignment: Alignment.centerLeft,
                            child: TextButton.icon(
                              icon: const Icon(Icons.add),
                              label: const Text('Add Stop'),
                              onPressed: _addWaypoint,
                            ),
                          ),
                          const SizedBox(height: 8),
                          // Category Filter Pills
                          SingleChildScrollView(
                            scrollDirection: Axis.horizontal,
                            child: Row(
                              children: _availableCategories.map((cat) {
                                final isSelected = _selectedCategories.contains(cat);
                                return Padding(
                                  padding: const EdgeInsets.only(right: 8.0),
                                  child: FilterChip(
                                    label: Text(cat, style: const TextStyle(fontSize: 12)),
                                    selected: isSelected,
                                    onSelected: (selected) {
                                      setState(() {
                                        if (selected) _selectedCategories.add(cat);
                                        else _selectedCategories.remove(cat);
                                      });
                                    },
                                  ),
                                );
                              }).toList(),
                            ),
                          ),
                          const SizedBox(height: 16),
                          ElevatedButton.icon(
                            style: ElevatedButton.styleFrom(
                              padding: const EdgeInsets.symmetric(vertical: 12),
                              backgroundColor: Theme.of(context).colorScheme.primary,
                              foregroundColor: Colors.white,
                            ),
                            icon: _isLoading ? const SizedBox.shrink() : const Icon(Icons.directions),
                            label: _isLoading ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : const Text('Generate Smart Route'),
                            onPressed: _isLoading ? null : _generateRoute,
                          ),
                        ],
                      ),
                    ),
                  ),

                  if (_errorMsg != null)
                    Padding(
                      padding: const EdgeInsets.only(top: 16.0),
                      child: Card(
                        color: Colors.red.shade50,
                        child: Padding(
                          padding: const EdgeInsets.all(16.0),
                          child: Text(_errorMsg!, style: const TextStyle(color: Colors.red)),
                        ),
                      ),
                    ),

                  // Route Results
                  if (_apiResponse != null && (_apiResponse!['routes'] as List).isNotEmpty) ...[
                    const SizedBox(height: 24),
                    Text('Route Options', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
                    const SizedBox(height: 8),
                    SingleChildScrollView(
                      scrollDirection: Axis.horizontal,
                      child: Row(
                        children: List.generate((_apiResponse!['routes'] as List).length, (index) {
                          final route = _apiResponse!['routes'][index];
                          final isSelected = index == _selectedRouteIndex;
                          return Padding(
                            padding: const EdgeInsets.only(right: 8.0),
                            child: ChoiceChip(
                              label: Text('Route ${index + 1}: ${route['distance_km']}km'),
                              selected: isSelected,
                              selectedColor: Theme.of(context).colorScheme.primary.withOpacity(0.2),
                              onSelected: (selected) {
                                if (selected) {
                                  setState(() => _selectedRouteIndex = index);
                                  _applyRouteSelection();
                                }
                              },
                            ),
                          );
                        }),
                      ),
                    ),
                    const SizedBox(height: 16),
                    Card(
                      elevation: 0,
                      shape: RoundedRectangleBorder(
                        side: BorderSide(color: Colors.grey.shade200),
                        borderRadius: BorderRadius.circular(12)
                      ),
                      child: Padding(
                        padding: const EdgeInsets.all(16.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            ListTile(
                              contentPadding: EdgeInsets.zero,
                              leading: const Icon(Icons.straighten),
                              title: const Text('Distance'),
                              trailing: Text('${_apiResponse!['routes'][_selectedRouteIndex]['distance_km']} km', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                            ),
                            ListTile(
                              contentPadding: EdgeInsets.zero,
                              leading: const Icon(Icons.timer),
                              title: const Text('Estimated Time'),
                              trailing: Text('${_apiResponse!['routes'][_selectedRouteIndex]['duration_mins']} mins', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 24),
                    Text('Corridor Gems', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
                    const SizedBox(height: 8),
                    // Use the appState gems for rendering interactive checkboxes
                    ...List.generate(appState.activeCorridorGems.length, (index) {
                      final gem = appState.activeCorridorGems[index];
                      final category = gem['category'] ?? '';
                      final isRecommended = appState.user.preferences.contains(category);
                      
                      return CheckboxListTile(
                        contentPadding: EdgeInsets.zero,
                        value: gem['isVisible'] ?? true,
                        onChanged: (val) {
                          if (val != null) {
                            appState.toggleGemVisibility(index, val);
                          }
                        },
                        secondary: const Icon(Icons.diamond, color: Colors.amber),
                        title: Row(
                          children: [
                            Expanded(child: Text(gem['name'], style: const TextStyle(fontWeight: FontWeight.w600))),
                            if (isRecommended) ...[
                              const Icon(Icons.star, color: Colors.amber, size: 14),
                              const SizedBox(width: 2),
                              const Text('Recommended', style: TextStyle(fontSize: 10, color: Colors.amber, fontWeight: FontWeight.bold)),
                            ]
                          ]
                        ),
                        subtitle: Text(category, style: TextStyle(color: Colors.grey.shade600)),
                        dense: true,
                        controlAffinity: ListTileControlAffinity.leading,
                      );
                    }),
                  ] else if (appState.activeRoutePolyline.isEmpty) ...[
                    // Show standard list of locations if no route is active
                    const SizedBox(height: 24),
                    Text('Explore Places', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
                    const SizedBox(height: 8),
                    ...displayLocations.map((loc) {
                      final category = loc['category'] ?? '';
                      final isRecommended = appState.user.preferences.contains(category);

                      return ListTile(
                        contentPadding: EdgeInsets.zero,
                        leading: CircleAvatar(
                          backgroundColor: Theme.of(context).colorScheme.secondary.withOpacity(0.2),
                          child: const Icon(Icons.place, color: Color(0xFF0F5132)),
                        ),
                        title: Row(
                          children: [
                            Expanded(
                              child: Text(loc['name'] ?? '', style: const TextStyle(fontWeight: FontWeight.bold)),
                            ),
                            if (isRecommended) ...[
                              const Icon(Icons.star, color: Colors.amber, size: 14),
                              const SizedBox(width: 2),
                              const Text('Recommended', style: TextStyle(fontSize: 10, color: Colors.amber, fontWeight: FontWeight.bold)),
                            ]
                          ],
                        ),
                        subtitle: Text(category),
                      );
                    }).toList(),
                  ],
                  // Extra padding at bottom for scrolling
                  const SizedBox(height: 60),
                ],
              ),
            );
          },
        ),
      ],
    );
  }
}

// ==========================================
// Screen 2: AI Audio Guide
// ==========================================
class AudioGuideTab extends StatefulWidget {
  const AudioGuideTab({Key? key}) : super(key: key);

  @override
  State<AudioGuideTab> createState() => _AudioGuideTabState();
}

class _AudioGuideTabState extends State<AudioGuideTab> {
  final _controller = TextEditingController();
  final AudioPlayer _audioPlayer = AudioPlayer();
  String _script = '';
  String? _audioUrl;
  bool _isLoading = false;

  @override
  void dispose() {
    _audioPlayer.dispose();
    _controller.dispose();
    super.dispose();
  }

  Future<void> _fetchAudioGuide() async {
    final locationName = _controller.text.trim();
    if (locationName.isEmpty) return;

    setState(() {
      _isLoading = true;
      _audioUrl = null;
    });
    try {
      final response = await http.get(Uri.parse('$apiBaseUrl/audio-guide/$locationName'));
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        setState(() {
          _script = data['script'];
          if (data['audio_url'] != null) {
            final base = apiBaseUrl.replaceAll('/api/v1', '');
            _audioUrl = '$base${data['audio_url']}';
          }
        });
      } else {
        setState(() => _script = 'Error: Could not fetch guide.');
      }
    } catch (e) {
      setState(() => _script = 'Error connecting to server.');
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(16.0),
      child: Column(
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                children: [
                  TextField(
                    controller: _controller,
                    decoration: const InputDecoration(
                      labelText: 'Location Name (e.g. Sigiriya)',
                      border: OutlineInputBorder(),
                      prefixIcon: Icon(Icons.search),
                    ),
                  ),
                  const SizedBox(height: 16),
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 12),
                        backgroundColor: Theme.of(context).colorScheme.primary,
                        foregroundColor: Colors.white,
                      ),
                      onPressed: _isLoading ? null : _fetchAudioGuide,
                      child: _isLoading ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : const Text('Fetch Audio Guide'),
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 24),
          if (_script.isNotEmpty)
            Expanded(
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: SingleChildScrollView(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(
                          'Audio Script',
                          style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold, color: Theme.of(context).colorScheme.primary),
                        ),
                        const Divider(),
                        const SizedBox(height: 8),
                        Text(
                          _script,
                          style: const TextStyle(fontSize: 16, height: 1.5),
                        ),
                        if (_audioUrl != null) ...[
                          const SizedBox(height: 24),
                          Container(
                            decoration: BoxDecoration(
                              color: Theme.of(context).colorScheme.primary.withOpacity(0.1),
                              borderRadius: BorderRadius.circular(30),
                            ),
                            padding: const EdgeInsets.symmetric(vertical: 8),
                            child: Row(
                              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                              children: [
                                IconButton(
                                  iconSize: 32,
                                  color: Theme.of(context).colorScheme.primary,
                                  icon: const Icon(Icons.play_circle_fill),
                                  onPressed: () => _audioPlayer.play(UrlSource(_audioUrl!)),
                                ),
                                IconButton(
                                  iconSize: 32,
                                  color: Theme.of(context).colorScheme.primary,
                                  icon: const Icon(Icons.pause_circle_filled),
                                  onPressed: () => _audioPlayer.pause(),
                                ),
                                IconButton(
                                  iconSize: 32,
                                  color: Theme.of(context).colorScheme.error,
                                  icon: const Icon(Icons.stop_circle),
                                  onPressed: () => _audioPlayer.stop(),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

// ==========================================
// Screen 3: Submit Gem
// ==========================================
class SubmitGemTab extends StatefulWidget {
  const SubmitGemTab({Key? key}) : super(key: key);

  @override
  State<SubmitGemTab> createState() => _SubmitGemTabState();
}

class _SubmitGemTabState extends State<SubmitGemTab> {
  final _nameController = TextEditingController();
  final _descController = TextEditingController();
  final MapController _mapController = MapController();
  
  String _selectedCategory = 'Hidden Gem';
  bool _isSubmitting = false;
  bool _isFetchingLocation = false;

  double _selectedLatitude = 7.8731;
  double _selectedLongitude = 80.7718;

  final List<String> _categories = ['Hidden Gem', 'Historical Site', 'Nature Reserve', 'Cultural Experience'];

  Future<void> _useCurrentLocation() async {
    setState(() => _isFetchingLocation = true);
    try {
      LocationPermission permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
        if (permission == LocationPermission.denied) {
          if (!mounted) return;
          ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Location permission denied')));
          return;
        }
      }
      
      if (permission == LocationPermission.deniedForever) {
        if (!mounted) return;
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Location permissions are permanently denied, we cannot request permissions.')));
        return;
      } 

      Position position = await Geolocator.getCurrentPosition(desiredAccuracy: LocationAccuracy.high);
      setState(() {
        _selectedLatitude = position.latitude;
        _selectedLongitude = position.longitude;
      });
      _mapController.move(LatLng(_selectedLatitude, _selectedLongitude), 13.0);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Error fetching location: $e')));
    } finally {
      if (mounted) setState(() => _isFetchingLocation = false);
    }
  }

  Future<void> _submitLocation() async {
    final name = _nameController.text.trim();
    final desc = _descController.text.trim();
    if (name.isEmpty || desc.isEmpty) return;

    setState(() => _isSubmitting = true);
    try {
      final response = await http.post(
        Uri.parse('$apiBaseUrl/locations/'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({
          'name': name,
          'description': desc,
          'latitude': _selectedLatitude,
          'longitude': _selectedLongitude,
          'category': _selectedCategory
        }),
      );

      if (response.statusCode == 201) {
        if (!mounted) return;
        ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Submission successful! Pending review.'), backgroundColor: Colors.green));
        _nameController.clear();
        _descController.clear();
      } else if (response.statusCode == 400) {
        final errorMsg = json.decode(response.body)['detail'];
        if (!mounted) return;
        ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Submission Rejected: $errorMsg'), backgroundColor: Colors.red));
      } else {
        throw Exception('Server returned ${response.statusCode}');
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Error: $e')));
      }
    } finally {
      if (mounted) setState(() => _isSubmitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16.0),
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                'Add a New Location',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold, color: Theme.of(context).colorScheme.primary),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 24),
              TextField(
                controller: _nameController,
                decoration: const InputDecoration(
                  labelText: 'Location Name',
                  border: OutlineInputBorder(),
                  prefixIcon: Icon(Icons.place),
                ),
              ),
              const SizedBox(height: 16),
              DropdownButtonFormField<String>(
                decoration: const InputDecoration(labelText: 'Category', border: OutlineInputBorder(), prefixIcon: Icon(Icons.category)),
                value: _selectedCategory,
                items: _categories.map((cat) {
                  return DropdownMenuItem(value: cat, child: Text(cat));
                }).toList(),
                onChanged: (val) {
                  if (val != null) setState(() => _selectedCategory = val);
                },
              ),
              const SizedBox(height: 16),
              
              // Mini Map for Location Selection
              Text('Pinpoint Location', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              SizedBox(
                height: 250,
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: FlutterMap(
                    mapController: _mapController,
                    options: MapOptions(
                      initialCenter: LatLng(_selectedLatitude, _selectedLongitude),
                      initialZoom: 7.5,
                      onTap: (tapPosition, point) {
                        setState(() {
                          _selectedLatitude = point.latitude;
                          _selectedLongitude = point.longitude;
                        });
                      }
                    ),
                    children: [
                      TileLayer(
                        urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                        userAgentPackageName: 'com.ceylonpath.app',
                      ),
                      MarkerLayer(
                        markers: [
                          Marker(
                            point: LatLng(_selectedLatitude, _selectedLongitude),
                            width: 40,
                            height: 40,
                            child: const Icon(Icons.location_on, color: Colors.red, size: 40),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 8),
              OutlinedButton.icon(
                icon: _isFetchingLocation ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2)) : const Icon(Icons.my_location),
                label: const Text('Use Current Location'),
                onPressed: _isFetchingLocation ? null : _useCurrentLocation,
              ),
              
              const SizedBox(height: 16),
              TextField(
                controller: _descController,
                maxLines: 4,
                decoration: const InputDecoration(
                  labelText: 'Description (AI Moderated)',
                  border: OutlineInputBorder(),
                  alignLabelWithHint: true,
                ),
              ),
              const SizedBox(height: 24),
              ElevatedButton(
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  backgroundColor: Theme.of(context).colorScheme.primary,
                  foregroundColor: Colors.white,
                ),
                onPressed: _isSubmitting ? null : _submitLocation,
                child: _isSubmitting ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : const Text('Submit Location', style: TextStyle(fontSize: 16)),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
