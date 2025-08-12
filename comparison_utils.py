"""
Utility functions for creating and managing song comparison files.
"""

def create_comparison_files(all_original_songs, all_found_items, all_not_found_items):
    """Create text files comparing original songs vs found songs."""
    
    # Create original songs file
    with open("original_songs.txt", "w", encoding="utf-8") as f:
        f.write("ORIGINAL SONGS LIST\n")
        f.write("==================\n\n")
        current_category = None
        for item in all_original_songs:
            if current_category != item['type']:
                current_category = item['type']
                f.write(f"\n{current_category}:\n")
                f.write("-" * len(current_category) + ":\n")
            f.write(f"  {item['artist']} - {item['song']}\n")
    
    # Create found songs file
    with open("found_songs.txt", "w", encoding="utf-8") as f:
        f.write("SUCCESSFULLY FOUND SONGS\n")
        f.write("========================\n\n")
        current_category = None
        for item in all_found_items:
            if current_category != item['type']:
                current_category = item['type']
                f.write(f"\n{current_category}:\n")
                f.write("-" * len(current_category) + ":\n")
            f.write(f"  ✓ {item['original_artist']} - {item['original_song']}\n")
            f.write(f"    Found as: {item['found_artist']} - {item['found_song']}\n")
            if 'track_count' in item:
                f.write(f"    Tracks added: {item['track_count']} individual tracks\n")
            if 'successful_query' in item and item['successful_query']:
                f.write(f"    Search strategy: {item['successful_query']}\n")
    
    # Create not found songs file
    with open("not_found_songs.txt", "w", encoding="utf-8") as f:
        f.write("SONGS NOT FOUND ON SPOTIFY\n")
        f.write("==========================\n\n")
        current_category = None
        for item in all_not_found_items:
            if current_category != item['type']:
                current_category = item['type']
                f.write(f"\n{current_category}:\n")
                f.write("-" * len(current_category) + ":\n")
            f.write(f"  ✗ {item['artist']} - {item['song']}\n")
            if 'tried_queries' in item:
                f.write(f"    Tried queries: {'; '.join(item['tried_queries'])}\n")
            elif 'query' in item:
                f.write(f"    Search query: {item['query']}\n")
            if 'potential_issues' in item and item['potential_issues']:
                f.write(f"    ⚠️  Potential issues: {', '.join(item['potential_issues'])}\n")


def print_summary(all_original_songs, all_found_items, all_not_found_items):
    """Print a summary of search results."""
    total = len(all_original_songs)
    found = len(all_found_items)
    not_found = len(all_not_found_items)
    success_rate = (found / total * 100) if total > 0 else 0
    
    # Count total tracks that will be added to playlist
    total_tracks_for_playlist = 0
    singles_count = 0
    albums_count = 0
    
    for item in all_found_items:
        if 'track_count' in item:  # This is an album/EP
            total_tracks_for_playlist += item['track_count']
            albums_count += 1
        else:  # This is a single track
            total_tracks_for_playlist += 1
            singles_count += 1
    
    print(f"\n=== SUMMARY ===")
    print(f"Original items: {total}")
    print(f"Found on Spotify: {found}")
    print(f"Not found on Spotify: {not_found}")
    print(f"Success rate: {success_rate:.1f}%")
    print(f"\n=== PLAYLIST DETAILS ===")
    print(f"Singles found: {singles_count}")
    print(f"Albums/EPs found: {albums_count}")
    print(f"Total tracks for playlist: {total_tracks_for_playlist}")
    
    print("\nComparison files created:")
    print("- original_songs.txt")
    print("- found_songs.txt") 
    print("- not_found_songs.txt")
    
    return success_rate
