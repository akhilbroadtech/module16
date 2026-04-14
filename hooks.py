# -*- coding: utf-8 -*-
##############################################################################
#                                                                            #
# Part of WebbyCrown Solutions (Website: www.webbycrown.com).                #
# Copyright © 2025 WebbyCrown Solutions. All Rights Reserved.                #
#                                                                            #
# This module is developed and maintained by WebbyCrown Solutions.           #
# Unauthorized copying of this file, via any medium, is strictly prohibited. #
# Licensed under the terms of the WebbyCrown Solutions License Agreement.    #
#                                                                            #
##############################################################################

"""
Post-installation hooks for dynamic_forms module
"""
import logging
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)


def post_init_hook(cr, registry):
    """
    Post-installation hook to update demo forms with correct target models
    This runs after the module is installed/upgraded
    """
    # In Odoo 16, post_init hooks are called with (cr, registry).
    # Build an env from the cursor so the existing logic can run unchanged.
    env = api.Environment(cr, SUPERUSER_ID, {})
    try:
        
        # Mapping of form XML IDs to their target models
        form_model_mapping = {
            'demo_crm_lead_form': 'crm.lead',
            'demo_project_task_form': 'project.task',
            'demo_sale_order_form': 'sale.order',
            'demo_product_inquiry_form': 'product.template',
            'demo_product_review_form': 'product.template',
        }
        
        # Get ir.model.data to find form records
        IrModelData = env['ir.model.data']
        IrModel = env['ir.model']
        DynamicForm = env['dynamic.form']
        
        for form_xmlid, model_name in form_model_mapping.items():
            try:
                # Find the form by XML ID
                form_data = IrModelData.search([
                    ('module', '=', 'dynamic_custom_odoo_form_builde'),
                    ('name', '=', form_xmlid),
                    ('model', '=', 'dynamic.form')
                ], limit=1)
                
                if form_data and form_data.res_id:
                    form = DynamicForm.browse(form_data.res_id)
                    if form.exists():
                        # Check if the target model exists
                        target_model = IrModel.search([
                            ('model', '=', model_name)
                        ], limit=1)
                        
                        if target_model:
                            # Update the form's target model
                            form.target_model_id = target_model
                            _logger.info('Updated %s to use model %s', form.name, model_name)
                        else:
                            _logger.info('Model %s not found, keeping default for %s', model_name, form.name)
            except Exception as e:
                _logger.warning('Error updating form %s: %s', form_xmlid, str(e))
                
    except Exception as e:
        _logger.warning('Error in post_init_hook for dynamic_custom_odoo_form_builde: %s', str(e))

