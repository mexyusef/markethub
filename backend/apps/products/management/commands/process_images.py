"""
Management command to process product images
"""
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q
from apps.products.models import Product, ProductImage
from apps.products.tasks import process_product_image, bulk_process_product_images


class Command(BaseCommand):
    help = 'Process product images'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--product-id',
            type=int,
            help='Process images for specific product ID'
        )
        parser.add_argument(
            '--image-id',
            type=int,
            help='Process specific image ID'
        )
        parser.add_argument(
            '--unprocessed-only',
            action='store_true',
            help='Process only unprocessed images'
        )
        parser.add_argument(
            '--failed-only',
            action='store_true',
            help='Reprocess failed images'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be processed without actually processing'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=10,
            help='Number of images to process in each batch'
        )
    
    def handle(self, *args, **options):
        # Build queryset based on options
        if options['image_id']:
            # Process specific image
            try:
                image = ProductImage.objects.get(id=options['image_id'])
                images = [image]
            except ProductImage.DoesNotExist:
                raise CommandError(f"Image with ID {options['image_id']} not found")
                
        elif options['product_id']:
            # Process images for specific product
            try:
                product = Product.objects.get(id=options['product_id'])
                images = product.images.all()
            except Product.DoesNotExist:
                raise CommandError(f"Product with ID {options['product_id']} not found")
                
        else:
            # Process all images based on filters
            images = ProductImage.objects.all()
            
            if options['unprocessed_only']:
                images = images.filter(is_processed=False)
            elif options['failed_only']:
                images = images.filter(processing_status='failed')
        
        # Apply additional filters
        if options['unprocessed_only'] and not options['image_id'] and not options['product_id']:
            images = images.filter(is_processed=False)
        
        # Count images to process
        total_images = images.count()
        
        if total_images == 0:
            self.stdout.write(
                self.style.WARNING('No images found to process')
            )
            return
        
        self.stdout.write(
            self.style.SUCCESS(f'Found {total_images} images to process')
        )
        
        if options['dry_run']:
            self.stdout.write(
                self.style.WARNING('DRY RUN - No images will be processed')
            )
            for image in images[:10]:  # Show first 10
                self.stdout.write(f"  - {image.id}: {image.product.name}")
            if total_images > 10:
                self.stdout.write(f"  ... and {total_images - 10} more")
            return
        
        # Process images in batches
        batch_size = options['batch_size']
        processed_count = 0
        
        for i in range(0, total_images, batch_size):
            batch = images[i:i + batch_size]
            
            self.stdout.write(
                f'Processing batch {i // batch_size + 1} '
                f'({len(batch)} images)...'
            )
            
            for image in batch:
                try:
                    if image.image:
                        # Queue processing task
                        process_product_image.delay(image.id, image.image.name)
                        processed_count += 1
                        
                        self.stdout.write(
                            f'  Queued: {image.id} - {image.product.name}'
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(
                                f'  Skipped: {image.id} - No image file'
                            )
                        )
                        
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(
                            f'  Error queuing {image.id}: {str(e)}'
                        )
                    )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully queued {processed_count} images for processing'
            )
        )
