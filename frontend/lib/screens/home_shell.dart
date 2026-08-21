import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../providers/providers.dart';
import 'dashboard_screen.dart';
import 'upload_chat_screen.dart';
import 'classifier_screen.dart';
import 'history_screen.dart';
import 'login_screen.dart';

/// Hosts the 4 main screens behind a Material 3 bottom navigation bar.
/// This is the single gate protected screens live behind -- there's no
/// per-route auth guard since the app has no named-route/redirect system,
/// so losing auth (explicit logout or a 401 mid-session) is handled once
/// here instead of in every screen.
class HomeShell extends ConsumerStatefulWidget {
  const HomeShell({super.key});

  @override
  ConsumerState<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends ConsumerState<HomeShell> {
  int _index = 0;

  final _screens = const [
    DashboardScreen(),
    UploadChatScreen(),
    ClassifierScreen(),
    HistoryScreen(),
  ];

  @override
  Widget build(BuildContext context) {
    ref.listen<AuthState>(authProvider, (previous, next) {
      if (!next.isAuthenticated && !next.loading) {
        if (next.error != null) {
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(next.error!)));
        }
        Navigator.of(context).pushAndRemoveUntil(
          MaterialPageRoute(builder: (_) => const LoginScreen()),
          (route) => false,
        );
      }
    });

    return Scaffold(
      body: IndexedStack(index: _index, children: _screens),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (i) => setState(() => _index = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.dashboard_outlined), selectedIcon: Icon(Icons.dashboard), label: 'Dashboard'),
          NavigationDestination(icon: Icon(Icons.chat_bubble_outline), selectedIcon: Icon(Icons.chat_bubble), label: 'Chat'),
          NavigationDestination(icon: Icon(Icons.bug_report_outlined), selectedIcon: Icon(Icons.bug_report), label: 'Classifier'),
          NavigationDestination(icon: Icon(Icons.history_outlined), selectedIcon: Icon(Icons.history), label: 'History'),
        ],
      ),
    );
  }
}
