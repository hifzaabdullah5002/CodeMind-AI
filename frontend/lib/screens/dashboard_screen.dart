import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/theme/app_theme.dart';
import '../models/models.dart';
import '../providers/providers.dart';
import '../widgets/fade_slide_in.dart';
import '../widgets/stat_card.dart';

class DashboardScreen extends ConsumerWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final dashboardAsync = ref.watch(dashboardProvider);
    final scheme = Theme.of(context).colorScheme;
    final isDark = ref.watch(themeModeProvider) == ThemeMode.dark;

    return Scaffold(
      body: RefreshIndicator(
        onRefresh: () async => ref.invalidate(dashboardProvider),
        child: CustomScrollView(
          slivers: [
            SliverToBoxAdapter(child: _Header(scheme: scheme, isDark: isDark, ref: ref)),
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(20, 20, 20, 24),
              sliver: SliverToBoxAdapter(
                child: dashboardAsync.when(
                  loading: () => const Padding(
                    padding: EdgeInsets.symmetric(vertical: 60),
                    child: Center(child: CircularProgressIndicator()),
                  ),
                  error: (err, _) =>
                      _ErrorState(message: err.toString(), onRetry: () => ref.invalidate(dashboardProvider)),
                  data: (stats) => Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Expanded(
                            child: SizedBox(
                              height: 130,
                              child: StatCard(
                                label: 'Repositories Analyzed',
                                value: stats.repositoriesAnalyzed,
                                icon: Icons.folder_open_rounded,
                                color: scheme.primary,
                              ),
                            ),
                          ),
                          const SizedBox(width: 14),
                          Expanded(
                            child: SizedBox(
                              height: 130,
                              child: StatCard(
                                label: 'Questions Asked',
                                value: stats.questionsAsked,
                                icon: Icons.forum_rounded,
                                color: scheme.tertiary,
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 14),
                      Row(
                        children: [
                          Expanded(
                            child: SizedBox(
                              height: 130,
                              child: StatCard(
                                label: 'Errors Classified',
                                value: stats.errorsClassified,
                                icon: Icons.bug_report_rounded,
                                color: scheme.error,
                              ),
                            ),
                          ),
                          const SizedBox(width: 14),
                          Expanded(
                            child: SizedBox(
                              height: 130,
                              child: StatCard(
                                label: 'Total Activity',
                                value: stats.repositoriesAnalyzed + stats.questionsAsked + stats.errorsClassified,
                                icon: Icons.insights_rounded,
                                color: scheme.secondary,
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 28),
                      Text(
                        'Errors by Category',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      const SizedBox(height: 12),
                      _CategoryBreakdown(scheme: scheme, breakdown: stats.categoryBreakdown),
                      const SizedBox(height: 28),
                      Text(
                        'Activity Over Time',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      const SizedBox(height: 12),
                      _ActivityTimeline(scheme: scheme, timeline: stats.activityTimeline),
                      const SizedBox(height: 28),
                      Text(
                        'Recent Activity',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      const SizedBox(height: 12),
                      if (stats.recentActivity.isEmpty)
                        _EmptyActivity(scheme: scheme)
                      else
                        ...stats.recentActivity.asMap().entries.map(
                              (e) => FadeSlideIn(index: e.key, child: _ActivityTile(item: e.value)),
                            ),
                    ],
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Header extends StatelessWidget {
  final ColorScheme scheme;
  final bool isDark;
  final WidgetRef ref;
  const _Header({required this.scheme, required this.isDark, required this.ref});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(20, 56, 20, 28),
      decoration: BoxDecoration(gradient: AppGradients.primary(scheme)),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'CodeMind AI',
                  style: TextStyle(color: Colors.white, fontSize: 24, fontWeight: FontWeight.w800, letterSpacing: -0.4),
                ),
                const SizedBox(height: 4),
                Text(
                  'Understand code. Decode errors.',
                  style: TextStyle(color: Colors.white.withValues(alpha: 0.85), fontSize: 13.5),
                ),
              ],
            ),
          ),
          _IconToggle(
            icon: isDark ? Icons.light_mode_rounded : Icons.dark_mode_rounded,
            onTap: () {
              final current = ref.read(themeModeProvider);
              ref.read(themeModeProvider.notifier).state =
                  current == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
            },
          ),
          const SizedBox(width: 10),
          _IconToggle(
            icon: Icons.logout_rounded,
            onTap: () => ref.read(authProvider.notifier).logout(),
          ),
        ],
      ),
    );
  }
}

class _IconToggle extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;
  const _IconToggle({required this.icon, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.white.withValues(alpha: 0.18),
      shape: const CircleBorder(),
      child: InkWell(
        customBorder: const CircleBorder(),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(10),
          child: Icon(icon, color: Colors.white, size: 20),
        ),
      ),
    );
  }
}

class _EmptyActivity extends StatelessWidget {
  final ColorScheme scheme;
  const _EmptyActivity({required this.scheme});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(vertical: 36),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLow,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
      ),
      child: Column(
        children: [
          Icon(Icons.history_toggle_off_rounded, size: 36, color: scheme.onSurfaceVariant.withValues(alpha: 0.6)),
          const SizedBox(height: 10),
          Text(
            'No activity yet',
            style: TextStyle(fontWeight: FontWeight.w600, color: scheme.onSurfaceVariant),
          ),
          const SizedBox(height: 4),
          Text(
            'Upload a repo or classify an error to get started',
            style: TextStyle(fontSize: 12.5, color: scheme.onSurfaceVariant.withValues(alpha: 0.8)),
          ),
        ],
      ),
    );
  }
}

/// Real-data-only breakdown of classified errors by category -- reuses the
/// same LinearProgressIndicator bar style already used for the confidence
/// meter in classifier_screen.dart, so it doesn't need a new charting
/// dependency.
class _CategoryBreakdown extends StatelessWidget {
  final ColorScheme scheme;
  final List<CategoryCount> breakdown;
  const _CategoryBreakdown({required this.scheme, required this.breakdown});

  @override
  Widget build(BuildContext context) {
    if (breakdown.isEmpty) {
      return _EmptyActivity(scheme: scheme);
    }
    final maxCount = breakdown.map((c) => c.count).reduce((a, b) => a > b ? a : b);

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLow,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
      ),
      child: Column(
        children: breakdown.asMap().entries.map((entry) {
          final item = entry.value;
          final color = CategoryStyles.colors[item.category] ?? scheme.primary;
          final icon = CategoryStyles.icons[item.category] ?? Icons.bug_report_rounded;
          return Padding(
            padding: EdgeInsets.only(bottom: entry.key == breakdown.length - 1 ? 0 : 12),
            child: Row(
              children: [
                Icon(icon, size: 16, color: color),
                const SizedBox(width: 8),
                SizedBox(
                  width: 92,
                  child: Text(item.category, style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600), overflow: TextOverflow.ellipsis),
                ),
                Expanded(
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(6),
                    child: LinearProgressIndicator(
                      value: item.count / maxCount,
                      minHeight: 8,
                      backgroundColor: color.withValues(alpha: 0.12),
                      color: color,
                    ),
                  ),
                ),
                const SizedBox(width: 10),
                Text('${item.count}', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: color)),
              ],
            ),
          );
        }).toList(),
      ),
    );
  }
}

/// Simple per-day activity bars over the last ~14 days, from real counts
/// only -- echoes stat_card.dart's count-up animation style rather than
/// pulling in a charting library.
class _ActivityTimeline extends StatelessWidget {
  final ColorScheme scheme;
  final List<ActivityDay> timeline;
  const _ActivityTimeline({required this.scheme, required this.timeline});

  @override
  Widget build(BuildContext context) {
    if (timeline.isEmpty) {
      return _EmptyActivity(scheme: scheme);
    }
    final maxCount = timeline.map((d) => d.count).reduce((a, b) => a > b ? a : b);

    return Container(
      padding: const EdgeInsets.fromLTRB(16, 20, 16, 12),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLow,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
      ),
      child: Column(
        children: [
          SizedBox(
            height: 90,
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: timeline.map((day) {
                final heightFraction = maxCount == 0 ? 0.0 : day.count / maxCount;
                return Expanded(
                  child: Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 3),
                    child: Tooltip(
                      message: '${day.day}: ${day.count}',
                      child: AnimatedContainer(
                        duration: const Duration(milliseconds: 500),
                        curve: Curves.easeOutCubic,
                        height: 6 + heightFraction * 78,
                        decoration: BoxDecoration(
                          color: scheme.primary.withValues(alpha: 0.2 + heightFraction * 0.6),
                          borderRadius: BorderRadius.circular(4),
                        ),
                      ),
                    ),
                  ),
                );
              }).toList(),
            ),
          ),
          const SizedBox(height: 8),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(timeline.first.day, style: TextStyle(fontSize: 10.5, color: scheme.onSurfaceVariant)),
              Text(timeline.last.day, style: TextStyle(fontSize: 10.5, color: scheme.onSurfaceVariant)),
            ],
          ),
        ],
      ),
    );
  }
}

class _ActivityTile extends StatelessWidget {
  final dynamic item;
  const _ActivityTile({required this.item});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final type = item['type'] as String;
    final (icon, color, label) = switch (type) {
      'repo_upload' => (Icons.folder_open_rounded, scheme.primary, 'Uploaded repository'),
      'chat_query' => (Icons.forum_rounded, scheme.tertiary, 'Asked'),
      _ => (Icons.bug_report_rounded, scheme.error, 'Classified as'),
    };

    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLow,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
      ),
      child: Row(
        children: [
          Container(
            width: 36,
            height: 36,
            decoration: BoxDecoration(color: color.withValues(alpha: 0.14), borderRadius: BorderRadius.circular(10)),
            child: Icon(icon, size: 18, color: color),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('$label: ${item['detail'] ?? '-'}',
                    maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5)),
                Text(item['at'] ?? '', style: TextStyle(fontSize: 11.5, color: scheme.onSurfaceVariant)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _ErrorState extends StatelessWidget {
  final String message;
  final VoidCallback onRetry;
  const _ErrorState({required this.message, required this.onRetry});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 40),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.cloud_off_rounded, size: 40),
            const SizedBox(height: 12),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 32),
              child: Text('Could not reach the backend.\n$message', textAlign: TextAlign.center),
            ),
            const SizedBox(height: 12),
            FilledButton(onPressed: onRetry, child: const Text('Retry')),
          ],
        ),
      ),
    );
  }
}
