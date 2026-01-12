"""Add ESG category column to covenants table

Revision ID: add_esg_category
Revises: 
Create Date: 2026-01-12

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'add_esg_category'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Add esg_category column to covenants table
    op.add_column('covenants', sa.Column('esg_category', sa.String(length=100), nullable=True))


def downgrade():
    # Remove esg_category column
    op.drop_column('covenants', 'esg_category')
