use strict;
use warnings;
my $filename = shift @ARGV or die "usage: perl report.pl FILE\n";
open my $input, '<:encoding(UTF-8)', $filename or die "open: $!\n";
my $header = <$input>;
die "header\n" unless defined $header && $header =~ /^book_id\tquantity\r?\n?$/;
my %totals;
while (my $line = <$input>) {
    $line =~ s/\r?\n$//;
    my ($id, $qty) = $line =~ /\A([1-9][0-9]{0,7})\t([0-9]{1,6})\z/;
    die "bad row $.\n" unless defined $qty;
    $totals{$id} += $qty;
}
close $input or die "close: $!\n";
for my $id (sort { $a <=> $b } keys %totals) {
    print "$id\t$totals{$id}\n";
}
